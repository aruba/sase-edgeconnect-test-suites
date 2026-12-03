import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_141_TE1221_NTP_false_alarm
]
class Test141TE1221NTPFalseAlarm(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-75137: Automation for CFD VXOA-72023 TE-1121
    author: rbaranwal
    Category/group: NTP
    CFD: TE-1121 VXOA-72023
    Supported version: <redacted-ip>+
    Test Steps:
    1. Default configuration of 1 or more ntp servers
    2. Remove All Ntp Server from cli
    3. "Configure the Ntp [domain] server
            a. Block the DNS Quries
            b. add Ntp domain No assication id returned"
    4. Remove the firewall rule to drop DNS Quries
    5. Block the NTP server ip address
    6. All the NTP server Blocked
    7. Remove all the firewall rule to drop
    8. Add one more Server from cli
    9. Add one more Server from cli - Maximum is 3
   10. Configure the NTP server Select the Time Zone example
        1. UTC
        2. Asia/kolkata
   11. Push the NTP configuration from the Template and Verifiy the time and date
   12. Verify that ntp update depends on "ntpq"
    """

    def setUp(self):
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.ntp_servers = self.drive_data['ntp_servers']

    def test_141_TE1221_NTP_false_alarm(self):
        spsess = self.spsession[self.sp1['name']]
        # Remove existing ntp servers on the appliance.
        output = spsess.execute("show ntp")
        lines = output.splitlines()
        for line in lines:
            if 'NTP server' in line:
                ntp_server = line.replace('NTP server ', '')
                spsess.execute("no ntp server " + ntp_server)
        # For the test, configure NTP alarm update duration to 1 mins.
        self.configure_NTP_alarm_time(spsess, 1)
        self.step.genStep("01: Configure 3 ntp servers, and verify no ntp alarm is raised.")
        for ntp_server in self.ntp_servers[0:3]:
            cmd = "ntp server %s" % ntp_server
            spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep("01: Passed")
        self.step.genStep("02: Remove all 3 configured ntp servers, and verify ntp unreachable alarm is raised.")
        # Remove all ntp servers, verify that ntp unreachable alarm is raised.
        for ntp_server in self.ntp_servers:
            cmd = "no ntp server %s" % ntp_server
            spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=1)
        self.step.genStep("02: Passed")
        # Block the DNS queries and verify ntp server unreachable alarm is raised.
        self.step.genStep("03: Block the DNS queries and verify ntp server unreachable alarm is raised.")
        cmd = "iptables -A OUTPUT -p udp --dport 53 -j DROP"
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        cmd = "ntp server %s" % self.ntp_servers[1]
        spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=1)
        self.step.genStep("03: Passed")
        self.step.genStep("04: Remove the firewall rule to drop DNS Queries, verify that alarm raised is removed.")
        # Remove the firewall rule to drop DNS Queries, verify that alarm raised is removed.
        cmd = "iptables -D OUTPUT -p udp --dport 53 -j DROP"
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep("04: Passed")
        # Block the NTP server ip address, verify no alarms are raised.
        self.step.genStep("05: Configure second NTP server. "
                          "Block first NTP server ip address, "
                          "verify no alarms are raised and reach field value becomes 0 in ntpq output.")
        cmd = "ntp server " + self.ntp_servers[2]
        spsess.execute(cmd)
        time.sleep(30)
        ntp_status = self.get_ntp_status(self.sp1)
        ntp_server_ips = [*ntp_status]

        cmd = "iptables -A INPUT -s %s -j DROP" % ntp_server_ips[0]
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)

        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        #Verify field reach becomes 0 for blocked ntp_server_ip[0], try for 15mins.
        for i in range(15):
            self.step.genInfo("Going for Iteration: %s/15" % str(i + 1))
            ntp_status = self.get_ntp_status(self.sp1)
            if int(ntp_status[ntp_server_ips[0]]['reach']) == 0:
                break
            self.step.genInfo("Going to sleep for 60secs.")
            time.sleep(60)
        assert_true(int(ntp_status[ntp_server_ips[0]]['reach']) == 0,
                    "Error: field Reach did not become 0 for the blocked ntp server " + ntp_server_ips[0])
        self.step.genStep("05: Passed")
        self.step.genStep("06: Block all the NTP server ip addresses, unreachable alarm shoud be raised. "
                          "and reach field value becomes 0 in ntpq output.")
        ntp_status = self.get_ntp_status(self.sp1)
        ntp_server_ips = [*ntp_status]
        # All the NTP server Blocked, verify that alarm is raised.
        applianceCliToShell(spsess)
        cmd = "iptables -A INPUT -s %s -j DROP" % ntp_server_ips[1]
        spsess.execute(cmd)
        # Disabling ip for other NTP server configured as well, as there might be a chance that some alternate ip is
        # assigned for the hostname configured.
        cmd = "iptables -A INPUT -s %s -j DROP" % ntp_server_ips[0]
        spsess.execute(cmd)
        applianceShellToCli(spsess)

        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=1)
        # Verify field reach becomes 0 for blocked ntp_server_ip[1]
        for i in range(15):
            self.step.genInfo("Going for Iteration: %s/15" % str(i+1))
            ntp_status = self.get_ntp_status(self.sp1)
            if int(ntp_status[ntp_server_ips[1]]['reach']) == 0:
                break
            self.step.genInfo("Going to sleep for 60 secs.")
            time.sleep(60)
        assert_true(int(ntp_status[ntp_server_ips[1]]['reach']) == 0,
                    "Error: field Reach did not become 0 for the blocked ntp server " + ntp_server_ips[1])
        self.step.genStep("06: Passed")
        # Remove all the firewall rule to drop, verify raised alarm is removed.
        self.step.genStep("07: Remove all the firewall rules, verify alarm is cleared")
        applianceCliToShell(spsess)
        cmd = "iptables -F"
        spsess.execute(cmd)
        applianceShellToCli(spsess)

        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep("07: Passed")
        # Add one more Server from cli
        self.step.genStep("08: Add one more NTP server from CLI, verify no alarm is raised.")
        cmd = "ntp server " + self.ntp_servers[3]
        spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep("08: Passed")
        # Add one more Server from cli - Maximum is 3, Verify that command returns error.
        self.step.genStep("09: Add one more NTP server from CLI, verify error and ntp server is not added")
        cmd = "ntp server 2.pool.ntp.org"
        output = spsess.execute(cmd)
        assert_true("Too many ntp servers: requested 4; maximum is 3" in output,
                    "ERROR: Did not get expected error messages while adding more than 3 ntp servers added")
        self.step.genStep("08: Passed")
        # Configure the NTP server Select the Time Zone example, Verify no alarms are generated.
        #         1. UTC
        #         2. Asia/kolkata
        self.step.genStep("09: Configure the NTP server Select the Time Zone example 1. UTC 2. Asia/kolkata")
        cmd = "clock timezone Asia Southern Kolkata"
        spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)

        cmd = "clock timezone UTC"
        spsess.execute(cmd)
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep("09: Passed")
        self.step.genStep("10: Verify that ntp update depends on ntpq")
        cmd = "cat /var/log/node.log | grep 'NTP_ALM: ntpq: stdout:' | wc -l"
        applianceCliToShell(spsess)
        output = spsess.execute(cmd)
        applianceShellToCli(spsess)
        assert_true(int(output) > 0, "Errror: Did not found ntpq log message in node.log")
        self.step.genStep("10: Passed")
        self.step.genStep("11: Push the NTP configuration from the Template and Verifiy the time and date")
        nepk = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        templateGroup = {
            "name":"Default Template Group","comment":"",
            "templates":[{
                "name":"datetime","valObject":{"timeTmp":{"now":{"datetime":"2024/07/25 09:07:24","date":"2024/07/25",
                                                                 "time":"09:07:24"},"zone":"UTC"},
                                               "ntp":{"enable":True,"server":{"address":{self.ntp_servers[1]:{
                                                   "prefer":False,"self":self.ntp_servers[1],"enable":True,"version":"4"},
                                                   self.ntp_servers[2]:{"prefer":False,"self":self.ntp_servers[2],"enable":True,
                                                                    "version":"4"}}}}}}]}
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % template, ["datetime"])
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % template, templateGroup)

        self.step.genStep("Apply Default template to ecva")
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % nepk, {"templateIds": ["Default Template Group"]})
        # wait for template config to sync to appliances.
        time.sleep(180)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        output = spsess.execute("show ntp")
        lines = output.splitlines()
        count = 0
        for line in lines:
            if 'NTP server' in line:
                ntp_server = line.replace('NTP server ', '')
                count += 1
                assert_true(ntp_server in [self.ntp_servers[1], self.ntp_servers[2]],
                            "Error: NTP server not present on appliance, post template configuration")
        assert_true(count == 2, "Error: All the ntp servers not seen on appliance, post template configuration")
        self.step.genStep("11: Passed")

    def tearDown(self):
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % template, [])
        self.step.genStep("Apply Default template to ecva")
        nepk = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % nepk, {"templateIds": []})
        # Wait for 120 secs for template changes to sync with appliances.
        time.sleep(120)
        spsess = self.spsession[self.sp1['name']]
        cmd = "iptables -F"
        applianceCliToShell(spsess)
        spsess.execute(cmd)
        applianceShellToCli(spsess)
        for ntp_server in self.ntp_servers:
            spsess.execute("no ntp server " + ntp_server)
        spsess.execute("ntp server " + self.ntp_servers[0])
        time.sleep(60)
        self.configure_NTP_alarm_time(spsess, 15)
