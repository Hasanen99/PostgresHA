# Create The Containers

## Node 1 (192.168.12.50)
podman run -d --network Net12 --ip 192.168.12.50 
-p 4080:4001 -p 4081:2380 -p 4082:2379  
--name etcd0 quay.io/coreos/etcd:v3.4.18 
/usr/local/bin/etcd 
-name etcd0  
-advertise-client-urls http://192.168.12.50:2379,http://192.168.12.50:4001  
-listen-client-urls http://0.0.0.0:2379,http://0.0.0.0:4001  
-initial-advertise-peer-urls http://192.168.12.50:2380  
-listen-peer-urls http://0.0.0.0:2380  
-initial-cluster-token etcd-cluster-1  
-initial-cluster etcd0=http://192.168.12.50:2380,etcd1=http://192.168.12.51:2380,etcd2=http://192.168.12.52:2380  
-initial-cluster-state new

## Node 2 (192.168.12.51)
podman run -d --network Net12 --ip 192.168.12.51 
-p 4083:4001 -p 4084:2380 -p 4085:2379  
--name etcd1 quay.io/coreos/etcd:v3.4.18  
/usr/local/bin/etcd 
-name etcd1  
-advertise-client-urls http://192.168.12.51:2379,http://192.168.12.51:4001  
-listen-client-urls http://0.0.0.0:2379,http://0.0.0.0:4001  
-initial-advertise-peer-urls http://192.168.12.51:2380  
-listen-peer-urls http://0.0.0.0:2380  
-initial-cluster-token etcd-cluster-1  
-initial-cluster etcd0=http://192.168.12.50:2380,etcd1=http://192.168.12.51:2380,etcd2=http://192.168.12.52:2380  
-initial-cluster-state new

## Node 3 (192.168.12.52)
podman run -d --network Net12 --ip 192.168.12.52 
-p 4086:4001 -p 4087:2380 -p 4088:2379  
--name etcd2 quay.io/coreos/etcd:v3.4.18 
/usr/local/bin/etcd  
-name etcd2  
-advertise-client-urls http://192.168.12.52:2379,http://192.168.12.52:4001  
-listen-client-urls http://0.0.0.0:2379,http://0.0.0.0:4001  
-initial-advertise-peer-urls http://192.168.12.52:2380  
-listen-peer-urls http://0.0.0.0:2380  
-initial-cluster-token etcd-cluster-1  
-initial-cluster etcd0=http://192.168.12.50:2380,etcd1=http://192.168.12.51:2380,etcd2=http://192.168.12.52:2380  
-initial-cluster-state new


## Postgresql Node 1 
apt update; apt upgrade -y; apt install vim -y; apt install patroni -y; apt install python3-pip -y; apt install python3-etcd

## PGbouncer for writes 
podman run -itd --name writebouncer --network Net12 --ip 192.168.12.90 
-p 7545:7545 
<!-- Port to listen on -->
-e PGBOUNCER_PORT 7545
<!-- Where to write logs -->
-e PGBOUNCER_LOG_FILE /tmp/pglogs
<!-- Pgbouncer template name when connect to -->
-e PGBOUNCER_DATABASE exmaple 
<!-- The database name on the postgres server (if not defined the default is same template name) -->
-e POSTGRESQL_DATABASE example 
<!-- HAproxy host -->
-e POSTGRESQL_HOST 192.168.12.80
<!-- HAproxy port to connect via the loadbalancer -->
-e PGBOUNCER_PORT 6545
<!-- Min connection to keep open ready for operate -->
-e PGBOUNCER_MIN_POOL_SIZE 10
-e POSTGRESQL_USERNAME=superman
-e POSTGRESQL_PASSWORD=pass
bitnami/pgbouncer

podman run -itd --name writebouncer --network Net12 --ip 192.168.12.90 
-p 7545:7545 
<!-- -e PGBOUNCER_PORT=7545
-e PGBOUNCER_LOG_FILE=/tmp/pglogs
-e PGBOUNCER_DATABASE=exmaple 
-e POSTGRESQL_DATABASE=example 
-e POSTGRESQL_HOST=192.168.12.80
-e PGBOUNCER_PORT=6545
-e PGBOUNCER_MIN_POOL_SIZE=10
-e POSTGRESQL_USERNAME=superman
-e POSTGRESQL_PASSWORD=pass -->
bitnami/pgbouncer 
/bin/bash

<!-- Pgbouncer config file -->
[databases]
example = host=192.168.12.80 port=6545 dbname=example
postgres = host=192.168.12.80 port=6545 dbname=postgres
[pgbouncer]
pidfile = pgbouncer.pid
listen_port = 7545
listen_addr = 0.0.0.0
auth_type = md5
auth_file = /opt/bitnami/pgbouncer/conf/userlist.txt
logfile = /opt/bitnami/pgbouncer/logs/pgbouncer.log
min_pool_size = 10
admin_users = superman

<!-- userlist.txt -->
"superman" "pass"