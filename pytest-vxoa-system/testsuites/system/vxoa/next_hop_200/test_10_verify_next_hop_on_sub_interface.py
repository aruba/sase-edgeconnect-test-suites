import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_10_verify_next_hop_on_sub_interface
]
class test10VerifyNextHopOnSubInterface(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC10 | Verify 200 next-hops per interface works on sub-interface interface
                        Verify 200 next-hops per interface works on Vlan.
        ---------

        Topology:
        ---------

         -----                              --------------------
        |TG-A| ----------------------------|Appliance ECV-A DUT|
        -----                              ---------------------
        eth1.40                             lan0.40
        IP: <redacted-ip>/24                   IP: <redacted-ip>/24
                                            Next Hop: <redacted-ip>

        Steps :
        --------
        1. Create vlan Subinterface on Tga -- eth1.40
        2. Assign ip address and add route to this vlan sub interface
        3. Ceate sub interface on ecv-A (DUT) -- lan0.40
        4. Configure IP address and assign tga eth1.40 IP address as the nexthop
        5. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Inside Init of test 10 file ")

    def test_10_verify_next_hop_on_sub_interface(self):

        self.tgs = createSpecificTgInfos()
        self.traffic_sess = self.tgs[0]['tgsess']
        self.step.genStep("Create sub interface %s on %s" % (self.tg_vlan[1] , self.tgs[0]['name']))
        self.traffic_sess.execute("ip link add link "+self.tg_vlan[0]+" name "+self.tg_vlan[1]+" type vlan id "+self.tg_vlan[2])
        self.traffic_sess.execute("ifconfig "+self.tg_vlan[1]+" "+self.tg_vlan_ip[0]+" netmask "+self.tg_vlan_ip[1]+" up")
        self.traffic_sess.execute("ip route add "+self.tg_vlan_ip[2]+" dev "+self.tg_vlan[1])
        time.sleep(30)
        self.step.genStep("Create vlan sub interface  %s on %s deployment page "
                          "and add %s ip %s as next hop "
                          % (self.ecv_vlan[1], self.spsessions[0].hostname, self.tg_vlan[1],self.tg_vlan_ip[0] ))
        self.configureSubInterfaceOnAppliance(interface_name=self.intf_nh[2], sp=self.sps[0],
                                              vlanIdStart=self.tg_vlan[2], ip=self.ecv_vlan[0])
        time.sleep(30)
        self.step.genStep("Verify  Next Hop on the Appliance %s for interface %s  " % (self.spsessions[0].hostname,self.ecv_vlan[1]))
        self.verify200NextHop(count=3, nh_intf=self.ecv_vlan[1])
        self.step.genStep("Verify vlan sub interface IP subnet on the Appliance %s" % self.spsessions[0].hostname)
        self.verify200subnet(count=1, search_key=self.tg_vlan_ip[2])

    def configureSubInterfaceOnAppliance(self, interface_name=None, vlanIdStart=40,
                                           sp=None,ip=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.json_data_old = copy.deepcopy(json_data)

        self.step.genInfo("configuring sub interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = ip
                subInterface_data["mask"] = 24
                subInterface_data["vlan"] = vlanIdStart
                subInterface_data["subif"] = None
                subInterface_data["wanNexthop"] = self.tg_vlan_ip[0]
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"]= 0
                subInterface_data["zone"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = ""
                subInterface_data["maxBW"] = {}
                self.step.genInfo(subInterface_data)
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)


    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:10 ")
            self.step.genStep("TC:10 Restore deployment page back to its original state")
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_old, self.sps[0])
            self.step.genStep("Clear vlan sub interface %s on %s" % (self.tg_vlan[1] , self.tgs[0]['name']))
            self.traffic_sess.execute("ip link delete "+self.tg_vlan[1])
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:10:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:10!!! ******')
