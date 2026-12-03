import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_Verify_Vrrp_Authentication_Values_That_Can_Be_Set_On_Appliances
]
class test_Verify_Vrrp_Authentication_Values_That_Can_Be_Set_On_Appliances(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp_08
    Verify the VRRP Authentication values that can be set on appliances
    author: wwei
    """


    def test_Verify_Vrrp_Authentication_Values_That_Can_Be_Set_On_Appliances(self):

        self.step.genStep("Configure vrrp on ecvb,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1])
        self.config_vrrp('130', self.vrrp_ip, self.sps[2])
        time.sleep(60)

        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecvb,ecvc")
        content_ecvb = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        content_ecvc = applianceGetBySp(RestURL.VRRP, sp=self.sps[2])[0]

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        assert_equal(content_ecvb['mode'], "master")
        assert_equal(content_ecvc['mode'], "backup")

        tcpdump_ecvb = self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        self.step.genStep("a.IP header TTL value should be 255")
        assert_true("ttl 255" in tcpdump_ecvb)

        self.step.genStep("b.Protocol field in IP header should be 112 (VRRP)")
        assert_true("VRRP (112)" in tcpdump_ecvb)

        self.step.genStep("c.IP Source should be LAN0 address of ECVb")
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)

        self.step.genStep("e.VRRP Protocol Version: 2")
        assert_true("VRRPv2" in tcpdump_ecvb)

        self.step.genStep("g.Virtual Router ID: 1")
        assert_true("vrid 1" in tcpdump_ecvb)

        self.step.genStep("h.Priority: 130")
        assert_true("prio 130" in tcpdump_ecvb)

        self.step.genStep("i.Auth Type: authtype simple")
        assert_true("authtype simple" in tcpdump_ecvb)

        self.step.genStep("j.Advertisement Interval: 1")
        assert_true("intvl 1s" in tcpdump_ecvb)

        self.step.genStep("k.IP address")
        assert_true(self.vrrp_ip in tcpdump_ecvb)

        self.step.genStep(lab_credentials.get('vrrp_auth'))
        assert_true(lab_credentials.get('vrrp_auth') in tcpdump_ecvb)

        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("delete vrrp on ecvb,ecvc")
        appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[1])
        appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[2])

        self.step.genStep("Repeat the tests with different length of auth string")
        self.step.genStep("Configure vrrp on ecvb,Authentication String: %s" % lab_credentials.get('vrrp_auth_alt'))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1], auth=lab_credentials.get('vrrp_auth_alt'))
        self.config_vrrp('130', self.vrrp_ip, self.sps[2], auth=lab_credentials.get('vrrp_auth_alt'))
        time.sleep(60)

        tcpdump_ecvb_2 = self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        self.step.genStep(lab_credentials.get('vrrp_auth_alt'))
        assert_true(lab_credentials.get('vrrp_auth_alt') in tcpdump_ecvb_2)

        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("delete vrrp on ecvb,ecvc")
        appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[1])
        appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[2])

        self.step.genStep("Repeat the tests with VRRP configured on VLAN sub-interfaces with different Auth strings")
        self.step.genStep("Configure vlan on ecvb")
        self.step.genStep("Configure sub-interface on ecvb")
        data_ecvb_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1421')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":self.ecvb_vlan,"mask":"24","vlan":"10","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":self.ecvb_sub_interface,"mask":"24","vlan":"20","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1416')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        appliancePostBySp("deployment",data=data_ecvb_deployment,sp=self.sps[1])


        self.step.genStep("Configure vlan on ecvc")
        self.step.genStep("Configure sub-interface on ecvc")
        data_ecvc_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1422')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":self.ecvc_vlan,"mask":"24","vlan":"10","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""},{"ip":self.ecvc_sub_interface,"mask":"24","vlan":"20","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1436')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1434')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1431')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1439')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1438')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        appliancePostBySp("deployment",data=data_ecvc_deployment,sp=self.sps[2])



        self.step.genStep("Configure vrrp on ecvb,Authentication String: 1234,vrrp %s"%(self.ecvb_sub_interface_vlan))
        data_ecvb_3=[{"id":0,"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"1","auth":"1234","desc":"","enable":"Up","priority":128,"vipaddr":self.ecvb_sub_interface_vlan,"interface":"lan0.20","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp(RestURL.VRRP,data_ecvb_3,sp=self.sps[1])

        self.step.genStep("Configure vrrp on ecvc,Authentication String: 1234,vrrp %s"%(self.ecvc_sub_interface_vlan))
        data_ecvc_3=[{"id":0,"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"1","auth":"1234","desc":"","enable":"Up","priority":128,"vipaddr":self.ecvc_sub_interface_vlan,"interface":"lan0.20","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp(RestURL.VRRP,data_ecvc_3,sp=self.sps[2])
        time.sleep(10)

        tcpdump_ecvb_3=self.spsessions[1].execute("tcpdump -i lan0.20 -vvv")
        assert_true("1234" in tcpdump_ecvb_3)

        self.connectAppliance()
        time.sleep(1)




    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            data_ecvb_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":self.ecvb_lan0,"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":self.ecvb_wan0,"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            appliancePostBySp("deployment", data=data_ecvb_deployment, sp=self.sps[1])

            data_ecvc_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":self.ecvc_lan0,"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":self.ecvc_lan1,"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":self.ecvc_wan0,"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1431')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":self.ecvc_wan1,"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1438')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            appliancePostBySp("deployment", data=data_ecvc_deployment, sp=self.sps[2])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

