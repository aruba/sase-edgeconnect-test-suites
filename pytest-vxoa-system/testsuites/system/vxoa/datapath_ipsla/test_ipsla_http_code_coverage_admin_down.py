import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_http,
    pytest.mark.test_ipsla_http_code_coverage_admin_down
]
class TestIpslaHttpCodeCoverageAdminDown(SystemVxoaIPSLAHTTPTemp,TestCase):
    """
    VXOA-62243: Testcase for http IP SLA monitor
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/32
    Test steps:
    1. Configure http ipsla and verify ipsla status up
    2. Bring down http ipsla
    3. verify msg in /var/log/messages
    4. Bring up http ipsla
    """
    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port_http'][2]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port_http'][2].split(":")[0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.monitor_log = "monitor.log"

    def before(self):
        self.spsession_ecvb = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_ecvb)
        self.spsession_ecvb.execute("nohup tail -f /var/log/messages | grep 'URL to stop monitoring' > %s &" % self.monitor_log)

    def systemVxoaIPSLATemp(self):

        self.removeAllIPSLA()
        self.before()
        self.configHTTPIPSLA()
        self.configureRoute(status=True)
        self.step.genStep('First time, Verify IPSLA is Up')
        time.sleep(60)
        self.checkIPSLAStateUp()
        time.sleep(30)

        self.step.genStep('Second time, Change configuration to cause IPSLA Down')
        self.configureRoute(status=False)
        time.sleep(80)
        self.checkIPSLAStateDown()
        time.sleep(30)

        self.spsession_ecvb.execute("killall -9 tail")
        log = self.spsession_ecvb.execute("cat %s" % self.monitor_log)

    def test_IpslaHttpCodeCoverageAdminDown(self):
        self.systemVxoaIPSLATemp()