import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_12_verify_next_hop_with_dhcp_on_wan0
]
class test12VerifyNextHopWithDhcpOnWan0(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC12 | Check and verify the Feature interaction with DHCP enabled interfaces.
        ---------

        Topology:
        ---------

        ---------------------                             -------------
        |Appliance ECV-A DUT|----------------------------|sqa200nh-vr1|
        ---------------------                            -------------
        Interface Wan0                                   Interface GigabitEthernet2
        IP: via DHCP                                     DHCP Sever IP: <redacted-ip>
        Netmask: via DHCP                                Netmask: 255.255.255.0
        NextHop: via DHCP                                Default Route: <redacted-ip>
                                                         Network <redacted-ip>/24
        Steps :
        --------
        1. Enable DHCP on wan0 Interface of ECV-A DUT
        2. Configure DHCP server on VR1 which is directly connected to ECV-A
        3. ECV-A wan0 should acquire IP address, netmask and NExt  Hop from DHCP server
        4. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Inside Init of test 12 file ")

    def test_12_verify_next_hop_with_dhcp_on_wan0(self):
        self.step.genStep(" Configure DHCP server on VR1 ")
        self.config_VR()
        self.step.genStep(" On deployment page of ecv-A "
                          " Enable DHCP on wan0 Interface wan0")
        self.configureDHCP(interface_name=self.intf_nh[0], sp=self.sps[0])
        time.sleep(30)
        self.step.genStep("Verify Appliance %s has acquired"
                          "IP address,Netmask & Next hop from DHCP Server"
                          "for interface %s  " % (self.spsessions[0].hostname,self.intf_nh[0]))
        self.verify200NextHop(count=2, nh_intf=self.intf_nh[0])
        self.step.genStep("Verify DHCP acquired IP subnet on the Appliance %s is learnt on subnet table" % self.spsessions[0].hostname)
        self.verify200subnet(count=1, search_key=self.dhcp[0])

    def configureDHCP(self, interface_name=None,sp=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.json_data_old = copy.deepcopy(json_data)
        self.step.genInfo("configuring  DHCP  on wan0 interface")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["ip"] = ""
                mIf["applianceIPs"][0]["mask"] = ""
                mIf["applianceIPs"][0]["wanNexthop"] = ""
                mIf["applianceIPs"][0]["dhcp"] = True
                mIf["applianceIPs"][0]["intf_mode"] = "dhcpv4"
                self.step.genInfo(mIf["applianceIPs"][0])
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def config_VR(self, VR=None, config=True):
        if VR == None:
            VR = self.vrs[0]
        if config:
            cmd = """ 
terminal length 0
config term
ip dhcp pool test_200_next_hop
network <redacted-ip> 255.255.255.0
default-router <redacted-ip>
exit
interface GigabitEthernet2
no  service instance 100 ethernet
ip add <redacted-ip> 255.255.255.0
exit
end
wr me
service dhcp
"""
        else:
            cmd = """
terminal length 0
config term
no ip dhcp pool test_200_next_hop
interface GigabitEthernet2
no ip add <redacted-ip> 255.255.255.0
service instance 100 ethernet
encapsulation untagged
exit
end
wr me
"""
        self.step.genInfo("Config being applied on VR1: \n%s" % cmd)
        for line in cmd.splitlines():
            output = VR['vr_sess'].execute(line)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:12 ")
            self.step.genStep("TC:12 Restore deployment page back to its original state")
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_old, self.sps[0])
            self.step.genStep("Clear DHCP configs on VR & restore to old config")
            self.config_VR(VR=None, config=False)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:12:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:12!!! ******')
