import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_stats_correct_for_natted_ips
]
class TestVerifyStatsCorrectForNattedIPs(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53400: Verify stats are correct for the natted ips
    author: Roxanne
    Orchestrator-top talkers
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_stats_correct_for_natted_ips(self):
        self.systemVxoaBranchNatTemp()

    def verifyOthers(self):
        self.step.genStep("Verify stats are correct for the natted ips")
        startTime = int(round(time.time())) - 14400
        endTime = int(round(time.time()))
        response = postGmsRestSession(GmsRestURL.STATS % (startTime, endTime), {"nePks": ["0.NE", "1.NE", "2.NE"]})
        self.step.genInfo(response)
        # list[dict]
        for group in response:
            if self.nat_ip in list(group.values()):
                self.step.genInfo("stats are correct for the natted ips")
                break
            else:
                continue

