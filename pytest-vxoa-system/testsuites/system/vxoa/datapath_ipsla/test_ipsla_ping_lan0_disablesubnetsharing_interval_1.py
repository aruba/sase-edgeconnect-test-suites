import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_lan0_disablesubnetsharing_interval_1
]
class TestIpslaPingLan0DisableSubnetSharingInterval1(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28324: IP SLA - Ping monitor - set monitor type=ping ; address =X.X.X.X; Interface= lan0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/1 sec;down-action=disable subnet sharing & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][1]

    """
    def checkDownResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        if len(metric) > 0:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')
    """

    def checkDownResults(self):
        flag = 0
        for iter in range(10):
            logging.info("Iteration #%s:" % (iter + 1))
            response = self.spsessions[3].execute("show subnet learned")
            metric = self.getMetrics(response)
            if len(metric) > 0:
                time.sleep(5)
                continue
            else:
                break
        if len(metric) > 0:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        flag = 0
        for iter in range(10):
            logging.info("Iteration #%s:" % (iter + 1))
            response = self.spsessions[3].execute("show subnet learned")
            metric = self.getMetrics(response)
            if len(metric) <= 0:
                time.sleep(5)
                continue
            else:
                break
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')

    def test_IpslaPingLan0DisableSubnetSharingInterval1(self):
        self.systemVxoaIPSLATemp()
