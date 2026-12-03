IDS/IPS Advance Security License
================================

To license our Portal Eng Account for Advance Security:
1. From Portal Eng, access Debug -> Manage Feature Licenses:
2. In the Add/Modify License Page:
   - Account -> select your portaleng account
   - EC Feature License -> Copy and Paste the following.  For reference you can look at my account “kennedy”  
{
    "adv_sec_standard": {
        "display": "EC-AS",
        "parent": "adv_sec",
        "licenseType": "counter",
        "value": 100,
        "min": 0,
        "max": 0,
        "unit": "",
        "expire": 8640000000000000
    },
    "adv_sec_unlimited": {
        "display": "EC-UL",
        "parent": "adv_sec",
        "licenseType": "counter",
        "value": 100,
        "min": 0,
        "max": 0,
        "unit": "",
        "expire": 8640000000000000
    },
    "adv_sec": {
        "display": "Advanced Security",
        "expire": 8640000000000000
    }
}
 
   - Select “Update”
 
This is only for adding Advance Security license. Assuming you need other licenses you will append this to your existing license.


IDS/IPS Requirements EC-V
=========================
Please raise lab case for EC-V to have:
Minimum cores: 8
Minimum Memory: 16 GB

################################# About rsyslog service for remote logging testcases ###################
autovrf-tga2 (tgs[0]) is expected to be configured as rsyslog server for remote_logging testcases.
Safe of copy of /etc/rsyslog.conf is stored in testscripts directory is copied to tg at /etc/ in each testcase.
Content of /etc/rsyslog.conf:
Following lines are uncommented in the above file while testing remote logging with UDP protocol port 514.
# Provides UDP syslog reception
# for parameters see http://www.rsyslog.com/doc/imudp.html
module(load="imudp") # needs to be done just once
input(type="imudp" port="514")

Testcases are with UDP/514, but in case needed to test TCP and any other port, then similar lines related to TCP
needs to be uncommented.

TCP SSL requires certificates, again not part this automation.

Commands on rsyslog server/tga2 to start and verify the service:
service rsyslog restart
service rsyslog status
netstat -an | grep 514
#########################################################################################################

