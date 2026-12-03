import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_lan0_modifysubnetmetric_interval_1
]
class TestIpslaPingLan0ModifySubnetMetricInterval1(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28322: IP SLA - Ping monitor - set monitor type=ping ; address =X.X.X.X; Interface= lan0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/1 sec;down-action=modify subnet metric & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][1]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][2]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][1]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][1]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.delta = 8

    """
    def checkDownResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            metric_current = self.metric_default + self.delta
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" does not work.')

        self.step.genStep('"modify subnet metric" works well.')

    def checkUpResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            metric_current = self.metric_default
            if int(metric[i]) != metric_current:
                assert_true(False, '"modify subnet metric" is not restored.')

        self.step.genStep('subnet metric is restored, "modify subnet metric" works well.')
    """

    def checkDownResults(self):
        flag = 0
        for iter in range(10):
            logging.info("Iteration #%s:" % (iter + 1))
            response = self.spsessions[3].execute("show subnet learned")
            metric = self.getMetrics(response)
            if len(metric) <= 0:
                time.sleep(5)
                continue
            for i in range(len(metric)):
                metric_current = self.metric_default + self.delta
                if int(metric[i]) != metric_current:
                    flag = 0
                    time.sleep(5)
                    continue
                else:
                    flag = 1
                    break
            if flag:
                break
        assert_true(flag, '"modify subnet metric" does not work.')
        self.step.genStep('"modify subnet metric" works well.')

    def checkUpResults(self):
        flag = 0
        for iter in range(10):
            logging.info("Iteration #%s" % (iter + 1))
            response = self.spsessions[3].execute("show subnet learned")
            metric = self.getMetrics(response)
            assert_true(len(metric) > 0, "There is no metric in learned table")
            if len(metric) <= 0:
                time.sleep(5)
                continue
            for i in range(len(metric)):
                metric_current = self.metric_default
                if int(metric[i]) != metric_current:
                    flag = 0
                    time.sleep(5)
                    continue
                else:
                    flag = 1
                    break
            if flag:
                break
        assert_true(flag, '"modify subnet metric" is not restored.')
        self.step.genStep('subnet metric is restored, "modify subnet metric" works well.')

    def test_IpslaPingLan0ModifySubnetMetricInterval1(self):
        self.systemVxoaIPSLATemp()
