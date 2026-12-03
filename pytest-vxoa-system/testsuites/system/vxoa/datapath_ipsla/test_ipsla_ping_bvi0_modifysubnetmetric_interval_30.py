import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping_bridge,
    pytest.mark.test_ipsla_ping_bvi0_modifysubnetmetric_interval_30
]
class TestIpslaPingBvi0ModifySubnetMetricInterval30(SystemVxoaIPSLABridgeTemp,TestCase):
    """
    VXOA-28682: IP SLA - Ping monitor - set monitor type=ping ; address =X.X.X.X; Interface= bvi0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=modify subnet metric & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][1]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][8]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][3]
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.delta = 8

    def checkDownResults(self):
        self.createTunnelTest()
        time.sleep(120)
        for i in range(0,10):
            response = self.spsessions[1].execute("show subnet learned")
            metric = self.getMetrics(response)
            time.sleep(20)
            if len(metric)>0:
                break
        response = self.spsessions[1].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            metric_current = self.metric_default + self.delta
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" does not work.')

        self.step.genStep('"modify subnet metric" works well.')

    def checkUpResults(self):
        time.sleep(120)
        response = self.spsessions[1].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            metric_current = self.metric_default
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" is not restored.')

        self.step.genStep('subnet metric is restored, "modify subnet metric" works well.')

    def test_IpslaPingBvi0ModifySubnetMetricInterval30(self):
        self.systemVxoaIPSLABridgeTemp()


    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.spsessions[0].execute("no interface tunnel test")
            self.spsessions[1].execute("no interface tunnel test")
            self.deleteIPSLARule()
            # self.__enableLocalSubnets('disable')
            self.upInterfaceForPing()
            self.restoreInterfaces()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
