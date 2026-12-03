import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_admin_up_down_lan_interface_nat_config_not_removed_verify_nat_works,
    pytest.mark.datapath_branch_nat_mini
]
class TestAdminUpDownLanInterfaceNATConfigNotRemoved(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53394: Admin up/down lan interface and verify that NAT config does not get removed and NAT works
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_admin_up_down_lan_interface_nat_config_not_removed_verify_nat_works(self):
        self.tgb['tgsess'].execute(('ifconfig eth1 ' + lab_credentials.get('ip_1599') + ' netmask 255.255.255.0 up'))
        self.tgb['tgsess'].execute(('ip route add 0.0.0.0/0 via ' + lab_credentials.get('ip_1598') + ' dev eth1'))
        self.systemVxoaBranchNatTemp()


    def configureProtocals(self):
        self.adminUpDownLanInterface(status=False)
        self.checkRuleCreatedByTunbug(self.spsessions[0])
        self.adminUpDownLanInterface(status=True)

    def checkLanInterfaceStatusUp(self, status=True):
        self.step.genStep("Check Lan interface status")
        response = self.spsessions[0].execute("show interfaces lan0")
        result = re.findall(r'Admin up:(.*)', response)[0].strip()
        if status:
            assert_true(result == "yes")
        else:
            assert_true(result == "no")

    def adminUpDownLanInterface(self, status=True):
        if status:
            self.step.genStep("Admin up lan interface")
            self.spsessions[0].execute("no interface lan0 shutdown")
            self.checkLanInterfaceStatusUp(status=True)
        else:
            self.step.genStep("Admin down lan interface")
            self.spsessions[0].execute("interface lan0 shutdown")
            self.checkLanInterfaceStatusUp(status=False)






