# PG HA - Branch Deploy
1. Create bridge network for the components in each node:
```
podman network create --subnet 192.168.0.0/16 --ip-range 192.168.5.0/24 --gateway 192.168.5.1 pgav
```
2. push etcd using quay.io etcd core image:
```
podman
run
-d
--network
etcdnet
--ip
<cont. ip>
-p
4001:4001
-p
2380:2380
-v /mnt/etcdata/:/var/lib/etcd/
--name
etcd0
quay.io/coreos/etcd:v3.4.18
/usr/local/bin/etcd
-name
etcd0
-advertise-client-urls
http://<Host IP>:4001
-listen-client-urls
http://0.0.0.0:4001
-initial-advertise-peer-urls
http://<Host IP>:2380
-listen-peer-urls
http://0.0.0.0:2380
-initial-cluster-token
pgav-1
-initial-cluster
etcd0=http://<Host1 IP>:2380,etcd1=http://<Host2 IP>:2380,etcd2=http://<Host3 IP>:2380
-initial-cluster-state
new
```
3. Create image of postgresql cotain patroni agent (official from patroni github repo):

and for patroni.yaml you can edit it befor build the container, or over-write it with volume (read only) later when run it.

```
restapi:
  listen: 0.0.0.0:8008
  connect_address: 127.0.0.1:8008

etcd:
  hosts:
    - 10.4.4.195:4001
    - 10.4.4.183:4001
    - 10.4.4.176:4001

bootstrap:
  dcs:
    ttl: 30
    loop_wait: 10
    retry_timeout: 10
    maximum_lag_on_failover: 1048576
    synchronous_mode: true
    synchronous_mode_strict: false
    postgresql:
      parameters:
        synchronous_commit: "on"
        synchronous_standby_names: "*"
        max_connections: 100
      pg_hba:
      - host replication replicator all md5
      - host all all all md5

  initdb:
  - encoding: UTF8
  - data-checksums

postgresql:
  listen: 0.0.0.0:5432
  connect_address: 127.0.0.1:5432
  data_dir: /var/lib/postgresql/data
  bin_dir: /usr/lib/postgresql/16/bin
  synchronous_mode: true
  synchronous_mode_strict: false
  parameters:
    wal_level: replica
    hot_standby: "on"
    max_wal_senders: 10
    max_replication_slots: 10
    wal_keep_size: 512MB
  pgpass: /tmp/pgpass0
```

4. Run the contianer of postgresql+patroni we just build:
```
podman run \
-d \
--replace \
--name pgn1 \
--network pgav \
--ip 194.168.5.6 \
-p 5432:5432 \
-p 8008:8008 \
-v /mnt/pg16/:/home/postgres/data \
-v /home/download/patroniv2/patroni.yaml:/home/postgres/postgres0.yml:ro \
-e POSTGRES_PASSWORD=12345 docker.io/hasahib/patroni:1.1.0
```
after run the above one -this will be the master node, create the super and replictor user explicitly, then start the first patroni.

5. Now start the other nodes as
```
podman run \
-itd \
--replace \
--name pgn2 \
--network pgav \
--ip 194.168.5.6 \
-p 5432:5432 \
-p 8008:8008 \
-v /mnt/pg16/:/home/postgres/data \
-v /tmp/patroni/patroni.yaml:/home/postgres/postgres0.yml \
-e POSTGRES_PASSWORD=12345 
docker.io/hasahib/patroni:1.1.0 /bin/bash
```
here we start replica nodes as normal VMs. Do not start postgresql service as standalone DB, cuz patroni will do that.

6. Start patroni which will build every thing around and replicate data from the master node before keep it running and maintain it's availability. just run:
```
patroni /home/postgres/postgres0.yaml
```
which is just the configuration file of patroni

7. Run pgpool container:
```
podman run --name pgpool -d \
  --network pgav \
  --ip 194.168.5.7 \
  -p 5433:5433 \
  -e TZ=Asia/Baghdad \
  -e PGPOOL_PORT_NUMBER=5433 \
  -e PGPOOL_ENABLE_POOL_HBA=no \
  -e PGPOOL_ENABLE_WATCHDOG=yes \
  -e PGPOOL_AUTO_FAILBACK=yes \
  -e PGPOOL_AUTO_RECOVERY=yes \
  -e PGPOOL_FAILBACK_COMMAND='pcp_attach_node %d' \
  -e PGPOOL_RECOVERY_USER=pgpool \
  -e PGPOOL_RECOVERY_PASSWORD=AgaMEPFHKamoWEz40gy4kT \
  -e PGPOOL_BACKEND_NODES="0:10.4.4.195:5432,1:10.4.4.183:5432,3:10.4.4.176:5432" \
  -e PGPOOL_BACKEND_APPLICATION_NAMES="pgn1,pgn2,pgn3" \
  -e PGPOOL_FAILOVER_ON_BACKEND_ERROR=yes \
  -e PGPOOL_SR_CHECK_USER=pgpool \
  -e PGPOOL_SR_CHECK_PASSWORD=AgaMEPFHKamoWEz40gy4kT \
  -e PGPOOL_POSTGRES_USERNAME=pgpool \
  -e PGPOOL_POSTGRES_PASSWORD=AgaMEPFHKamoWEz40gy4kT \
  -e PGPOOL_ADMIN_USERNAME=pgpool \
  -e PGPOOL_ADMIN_PASSWORD=AgaMEPFHKamoWEz40gy4kT \
  -e PGPOOL_ENABLE_LOAD_BALANCING=yes \
  -e PGPOOL_ENABLE_STATEMENT_LOAD_BALANCING=yes \
  -e PGPOOL_REJECT_WRITE_ON_REPLICA=yes \
  -e PGPOOL_NUM_INIT_CHILDREN=512 \
  -e PGPOOL_MAX_POOL=20 \
  -e PGPOOL_HEALTH_CHECK_PERIOD=5 \
  -e PGPOOL_HEALTH_CHECK_TIMEOUT=10 \
  -e PGPOOL_HEALTH_CHECK_MAX_RETRIES=5 \
  -e PGPOOL_HEALTH_CHECK_RETRY_DELAY=3 \
  -e PGPOOL_HEALTH_CHECK_PSQL_TIMEOUT=15 \
  -e PGPOOL_DETACH_FALSE_PRIMARY=yes \
  -e PGPOOL_USE_TCP=yes \
  --health-cmd="/opt/bitnami/scripts/pgpool/healthcheck.sh" \
  --health-interval=5s \
  --health-timeout=5s \
  --health-retries=2 \
  --health-on-failure=restart \
  bitnami/pgpool:4.6.0
```