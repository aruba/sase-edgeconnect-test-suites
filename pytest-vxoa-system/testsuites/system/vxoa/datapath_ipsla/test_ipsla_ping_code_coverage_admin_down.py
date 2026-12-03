import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_code_coverage_admin_down
]
class TestIpslaPingCodeCoverageAdminDown(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-62244: Testcase for ping IP SLA monitor
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/31
    Test steps:
    1. Configure ping ipsla and verify ipsla status up
    2. Bring down ping ipsla
    3. verify msg in /var/log/messages
    4. Bring up ping ipsla
    """
    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][5]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][3]
        self.monitor_label = 'DATA'
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.monitor_log = "monitor.log"

    def before(self):
        self.createPassthroughTunnel()
        self.spsession_ecvb = ApplianceSession(self.sps[2])
        applianceCliToShell(self.spsession_ecvb)
        self.spsession_ecvb.execute(
            "nohup tail -f /var/log/messages | grep 'IP to stop monitoring' > %s &" % self.monitor_log)

    def after(self):
        self.deletePassthroughTunnel()
        self.spsession_ecvb.close()

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in [self.spsessions[2], self.spsessions[3]]:
            for i in range(30):
                response = getTunnelInfo(sess)
                if 'Up - ' in response['Oper'].strip():
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False
    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def configIPSLA(self):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        ipsla_data = {"MGR_ip-monitor_2":
                        {"operation":
                         {"OPR_ip-monitor_3":
                              {"type":"ip-monitor","ip-monitor-ip":(lab_credentials.get('ip_1104')),"ka":"1","sample-int":"300",
                               "up-thresh":"3","dn-thresh":"30","loss-up-thresh":0,"loss-dn-thresh":0,
                               "rtt-up-thresh":0,"rtt-dn-thresh":0,"port-name":"lan0","metric-combination":"metric-or"}}
                        ,"upAction":"def-alarm","downAction":"alarm","enable":True,"comment":"","interval":"30",
                     "gms_marked":False}}
        appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[2])

    def ipslaUpDown(self, enable=True):
        self.step.genStep("On ECVb, configure IPSLA with VRRP Monitor")
        ipsla_data = applianceGetBySp('ipsla/config/managers', self.sps[2])
        ipsla_data['MGR_ip-monitor_2']['enable'] = enable
        appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[2])

    def systemVxoaIPSLATemp(self):
        self.createIPSecTunnels()
        assert_true(self.__verifyTunnelStatus())
        self.__enableLocalSubnets()
        self.monitorLabelIsMplsOrData()
        self.before()
        self.configIPSLA()
        self.checkIPSLAStateUp()
        time.sleep(60)
        self.ipslaUpDown(enable=False)
        time.sleep(10)
        self.spsession_ecvb.execute("killall -9 tail")
        log = self.spsession_ecvb.execute("cat %s" % self.monitor_log)
        self.ipslaUpDown()
        self.after()
        assert_true("IP to stop monitoring" in log)

    def test_IpslaPingCodeCoverageAdminDown(self):
        self.systemVxoaIPSLATemp()
