import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_with_ipsla_configured_on_lan_side
]
class TestEnableNATWithIPSLAConfiguredOnLanSide(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53390:Enable NAT with IPSLA configured on LAN side and verify NAT works
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_enable_nat_with_ipsla_configured_on_lan_side(self):
        self.systemVxoaBranchNatTemp()

    def configIPSLAForInterface(self):
        self.step.genStep('Add IP SLA rule for Interface monitor on appliance.')
        self.spsessions[0].execute(
            "ip-tracking action DN_ACTION_tun-dn_9 attributes type=tun-dn;tun-alias=Passthrough_lan0")
        self.spsessions[0].execute(
            "ip-tracking action UP_ACTION_tun-up_10 attributes type=tun-up;tun-alias=Passthrough_lan0")
        self.spsessions[0].execute(
            "ip-tracking manager MGR_port-monitor_7 attributes operation=OPR_port-monitor_8;up-action=UP_ACTION_tun-up_10;dn-action=DN_ACTION_tun-dn_9;interval=30")
        self.spsessions[0].execute(
            "ip-tracking operation OPR_port-monitor_8 attributes type=port-monitor;port-name=lan0")

    def checkIPSLAStateUp(self, loop=30, status=True):
        expected = "Up" if status else "Down"
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status is %s' % (i, expected))
            result = self.getIPTrackingStatus()
            if result['Oper Status'] == expected:
                self.step.genStep("Oper Status is %s" % expected)
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not %s over 30 times." % expected)

    def checkLanInterfaceStatusUp(self, status=True):
        self.step.genStep("Check Lan interface status")
        response = self.spsessions[0].execute("show interfaces lan0")
        result = re.findall(r'Admin up:(.*)', response)[0].strip()
        if status:
            assert_true(result == "yes")
        else:
            assert_true(result == "no")

    def deleteIPSLARule(self):
        self.step.genStep('Delete IP SLA on appliance')
        self.spsessions[0].execute('no ip-tracking action DN_ACTION_tun-dn_9')
        self.spsessions[0].execute('no ip-tracking action UP_ACTION_tun-up_10')
        self.spsessions[0].execute('no ip-tracking manager MGR_port-monitor_7')
        self.spsessions[0].execute('no ip-tracking operation OPR_port-monitor_8')
        time.sleep(10)

    def getIPTrackingStatus(self):
        response = self.spsessions[0].execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def configureProtocals(self):
        self.configIPSLAForInterface()
        self.checkIPSLAStateUp()
        self.spsessions[0].execute("interface lan0 shutdown")
        self.checkLanInterfaceStatusUp(status=False)
        self.checkIPSLAStateUp(status=False)
        self.spsessions[0].execute("no interface lan0 shutdown")
        self.checkLanInterfaceStatusUp(status=True)
        self.checkIPSLAStateUp()

    def after(self):
        self.deleteIPSLARule()