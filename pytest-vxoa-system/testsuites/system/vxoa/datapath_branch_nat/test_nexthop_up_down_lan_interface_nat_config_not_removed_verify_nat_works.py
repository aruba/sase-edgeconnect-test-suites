import lab_credentials
import pytest
# coding=utf-8
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_nexthop_up_down_lan_interface_nat_config_not_removed_verify_nat_works,
    pytest.mark.datapath_branch_nat_mini
]
class TestNexthopUpDownLanInterfaceNATConfigNotRemoved(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53395: Next hop up/down for LAN interface and verify that  NAT config does not get removed and NAT workss
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        # self.trans_src = "<redacted-ip>/32"
        self.trans_dst = ""
        self.trans_src = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.tgb1_eth1 = (lab_credentials.get('ip_1599') + "/24")

    def configNATPool(self, sp):
        pass

    def test_nexthop_up_down_lan_interface_nat_config_not_removed_verify_nat_works(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.step.genStep("Admin down nexthop for lan interface")
        self.tgb['tgsess'].execute("ifdown eth1")
        self.checkLanInterfaceStatusUp(status=False)
        self.checkRuleCreatedByTunbug(self.spsessions[0])
        #self.tgb['tgsess'].execute("ifup eth1")
        res = self.tgb['tgsess'].execute(
            "cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1")
        if res == "cp: overwrite '/etc/sysconfig/network-scripts/ifcfg-eth1'? ":
            self.tgb['tgsess'].execute("yes")
        self.tgb['tgsess'].execute("ifdown eth1")
        time.sleep(10)
        self.tgb['tgsess'].execute("ifconfig eth1 {} up".format(self.tgb1_eth1))
        self.tgb['tgsess'].execute(('ip route add 0.0.0.0/0 via ' + lab_credentials.get('ip_1598') + ' dev eth1'))
        time.sleep(10)
        self.checkLanInterfaceStatusUp(status=True)

    def checkLanInterfaceStatusUp(self, status=True):
        self.step.genStep("Check Lan interface status")
        response = self.tgb['tgsess'].execute("ifconfig eth1")
        self.step.genInfo(response)
        #result = re.findall(r'eth1', response)
        result = [i for i in response.split("\r\n") if 'inet' in i]
        if status:
            assert_true(result != [])
        else:
            assert_true(result == [])






