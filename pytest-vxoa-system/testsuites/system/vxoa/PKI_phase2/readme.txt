

Notes*
####### Cisco LibEST server #######
1)EST_CSR_ATTR runserver.sh should be from "secp384", should not use from brainpool.
Following is the sample of runserver.sh file.

[root@SQA-AUTO16-TGA1 server]# cat runserver.sh
#!/bin/sh
export EST_TRUSTED_CERTS=./trustedcerts.crt
export EST_CACERTS_RESP=./estCA/cacert.crt
export EST_OPENSSL_CACONFIG=./estExampleCA.cnf
export EST_CSR_ATTR="MCYGBysGAQEBARYGCSqGSIb3DQEJAQYFK4EEACIGCWCGSAFlAwQCAg=="
export LD_LIBRARY_PATH=/root/libest/src/est/.libs

2)This suite does not enable common criteria.

3) The preconfigured Cisco libest for automation testbed(sqa-auto16) can be found from the below sharepoint link,
unzip and move the "libest" directory under /root.

https://hpe.sharepoint.com/:u:/r/teams/ecorg_engineering/SQA/SQA/testplans/PKI%20Phase%202/libest_automation.zip?csf=1&web=1&e=ERjOSS

4)TGA1- is the EST server and "autoesttga" as the EST server hostname
 which is configured in the /root/libest/example/server/ext.cnf.


