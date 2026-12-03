import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_11_verify_ipv6_next_hop
]
class test11VerifyIPv6NextHop(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC11 | Configure some IPv6 next hops and check the table on DUT.
        ---------       Change some IPV4 routes to IPv6 and verify the table.

        Topology:
        ---------

         -----                              --------------------
        |TG-A| ----------------------------|Appliance ECV-A DUT|
        -----                              ---------------------
        eth1                                lan0 {dual stack}
        IPv6: <redacted-ip>/64                   IPv6: <redacted-ip>/64
                                            Next Hop: <redacted-ip>

        Steps :
        --------
        1. Create ipv6 inerface on Tga -- eth1
        2. Assign ipv6 address to eth1 interface
        3. Ceate ipv6 interface on ecv-A (DUT) -- lan0
        4. Configure IPv6 address and assign tga eth1 IPv6 address as the nexthop
        5. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Inside Init of test 11 file ")

    def test_11_verify_ipv6_next_hop(self):

        self.tgs = createSpecificTgInfos()
        self.traffic_sess = self.tgs[0]['tgsess']
        self.step.genStep("Create ipv6 interface on %s on %s and assign ipv6 address to it"
                          % (self.tg_vlan[0],self.tgs[0]['name'] ))
        self.traffic_sess.execute("ip addr add "+self.ipv6_tg[0]+" dev "+self.tg_vlan[0])
        time.sleep(30)
        self.step.genStep(" On deployment page of %s "
                          " Create ipv6 interface on %s,"
                          " configure a ipv6 address on this interface"
                          " and add %s ipv6 address %s of %s as next hop "
                          % ( self.spsessions[0].hostname ,self.intf_nh[2], self.tg_vlan[0],self.ipv6_tg[0],self.tgs[0]['name'] ))
        self.configureIPv6interface(interface_name=self.intf_nh[2],
                                    sp=self.sps[0],ipv6=self.ipv6_ecv[0])

        time.sleep(30)
        self.step.genStep("Verify  IPv6 Next Hop on the Appliance %s for interface %s  " % (self.spsessions[0].hostname,self.ipv6_ecv[1]))
        self.verify200NextHop(count=3, nh_intf=self.ipv6_ecv[1])
        self.step.genStep("Verify  IPv6 subnet on the Appliance %s " % self.spsessions[0].hostname)
        self.verify200subnet(count=1, search_key=self.ipv6_ecv[2])

    def configureIPv6interface(self, interface_name=None,sp=None,ipv6=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.json_data_old = copy.deepcopy(json_data)

        self.step.genInfo("configuring ipv6 interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                ipv6intf_data = {}
                ipv6intf_data["ip"] = self.ipv6_ecv[0]
                ipv6intf_data["mask"] = 64
                ipv6intf_data["vlan"] = ""
                ipv6intf_data["subif"] = None
                ipv6intf_data["wanNexthop"] = self.ipv6_tg[0].split("/")[0]
                ipv6intf_data["wanSide"] = False if interface_name.startswith("lan") else True
                ipv6intf_data["lanSide"] = False if interface_name.startswith("wan") else True
                ipv6intf_data["dhcp"] = False
                ipv6intf_data["harden"] = 0
                ipv6intf_data["zone"] = 0
                ipv6intf_data["behindNAT"] = "none"
                ipv6intf_data["label"] = ""
                ipv6intf_data["maxBW"] = {}
                self.step.genInfo(ipv6intf_data)
                mIf["applianceIPs"].append(ipv6intf_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:11 ")
            self.step.genStep("TC:11 Restore deployment page back to its original state")
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_old, self.sps[0])
            self.step.genStep("Clear ipv6 interface and its address on %s" % self.tgs[0]['name'])
            self.traffic_sess.execute("ip addr del "+self.ipv6_tg[0]+" dev "+self.tg_vlan[0])
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:11:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:11!!! ******')
