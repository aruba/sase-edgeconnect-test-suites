import pytest
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_TE_1174_VXOA_68519,
    pytest.mark.test_TE_1174_VXOA_68519
]
class test_TE_1174_VXOA_68519(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-78778: Automation for CFD VXOA-68519 TE-1174
    author: Nithya Veluswamy
    Category/group: BG& OSPF
    CFD: TE-1174 VXOA 68519
    Supported version: <redacted-ip> <redacted-ip> <redacted-ip> <redacted-ip> <redacted-ip>
    Test Steps:
    1. Configure OSPF on VR1 & redistribute Management Network on OSPF
    2. Configure OSPF & OSPF Neighgbor on ECVA
    3. Verify OSPF Neighbor State on ECVA
    4. Configure BGP on VR2
    5. Configure BGP & Neighbor
    6. Verify Neighbor BGP state on ECVA
    7. Verify if Mgmt Route is redistributed to VR2 over BGP
    8. Verify "show rtm rib" output on ECVA has two routes to Mgmt IP (<redacted-ip>)
        One Unknown & one OSPF Route.
    9. Verify Unknown route AD is 255
    10. Restart Routerd Process
    11. Verify if Unknown route AD remains 255 after the routerd Restart.
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.router_id = self.drive_data['router_id'][0]
        self.mgmt_ip= self.tb_para['ECVA-MGMT0']
        last_oct=re.search("\d+.\d+.\d+.(\d+)",self.mgmt_ip).group(1)
        self.mgmt_nw=self.mgmt_ip.replace(last_oct,'0')
        self.mgmt_nw_mask = self.mgmt_nw+"/24"
        self.ecva_wan2 = self.tb_para['ECVA-WAN2']
        self.ecva_lan1 = self.tb_para['ECVA-LAN1']
        last_oct= re.search("\d+.\d+.\d+.(\d+)",self.ecva_lan1).group(1)
        self.ecva_lan1_nw = self.ecva_lan1.replace('.'+last_oct,'.0')
        self.vr2_gig1 = self.tb_para['VR2-GIGABITETHERNET1']
        self.vr1_gig1 = self.tb_para['VR1-GIGABITETHERNET1']
        self.asn = self.drive_data['asn'][0]
        self.r_asn = self.drive_data['rem_asn'][0]

        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.vrs = createSpecificVRInfo(["VR1", "VR2"])

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configureBGP(self, sp, routerID, vrf_id='0', asn=2):
        json_data = {"enable":True,"asn":asn,"rtr_id":routerID,"graceful_restart_en":False,
                     "max_restart_time":120,"stale_path_time":150,"remote_as_path_advertise":False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableBGP(self, sp, vrf_id='0'):
        json_data = {"enable": False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureBGPNeighbour(self, sp, interface, neighbour_ip, asn='2', vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, sp)
        json_data[neighbour_ip] = {"self":neighbour_ip,"remote_as":asn,"type":"Branch",
                                   "next_hop_self":False,"password":"","enable":True,"ka":30,
                                   "hold":90,"lcl_interface":interface,
                                   "rtmap_inbound":"default_rtmap_bgp_inbound_br",
                                   "rtmap_outbound":"default_rtmap_bgp_outbound_br"}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyBGPNeighbourState(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_STATE % vrf_id, sp)
        assert_true(json_data['neighbor']['neighborState'][0]['peer_state_str'] == 'Established')

    def configureOSPF(self, sp, routerID,vrf_id='0'):
        json_data = {"enable": True, "routerId": routerID, "redistMapToOSPF":
            "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableOSPF(self, sp, routerID, vrf_id='0'):
        json_data = {"enable": False, "routerId": routerID, "redistMapToOSPF":
            "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureOSPFinterface(self, sp, interface, vrf_id="0"):
        json_data = {interface: {"self": interface, "cost": 1, "area": ("0.0.0.0"), "priority": 1,
                                 "transmitDelay": 1,"retransmitInterval": 4, "helloInterval": 10,
                                 "deadInterval": 40, "authType": "None","adminStatus": True}}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyOSPFNeighbour(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % vrf_id, sp)
        self.step.genInfo(json_data)
        assert_true(json_data['neighborState'][0]['neighbor_state'] == 'Full')

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def test_TE_1174_VXOA_68519(self):
        cmd_list = ["conf t",
                    "no router ospf 1",
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)

        cmd_list = ["conf t",
                    "no router bgp 300",
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)
        self.disableOSPF(self.sp1, routerID=self.router_id)
        self.disableBGP(self.sp1)
        self.step.genInfo("Configure OSPF on VR1 & redistribute Management Network on OSPF")
        cmd_list = ["conf t",
                    "router ospf 1",
                    "passive-interface GigabitEthernet3",
                    ("network %s 0.0.0.255 area 1") % self.mgmt_nw,
                    ("network %s 0.0.0.255 area 0") % self.ecva_lan1_nw,
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)

        self.step.genStep("Configure OSPF & OSPF Neighgbor on ECVA")
        self.configureOSPF(self.sp1, routerID=self.router_id)
        self.configureOSPFinterface(self.sp1, "lan1")

        time.sleep(60)

        self.step.genStep("Verify OSPF Neighbor State on ECVA")
        self.verifyOSPFNeighbour(self.sp1)

        self.step.genStep("Configure BGP on VR VR2")
        cmd_list = ["conf t",
                    "router bgp %s" % self.r_asn,
                    "bgp log-neighbor-changes",
                    "neighbor %s remote-as %s" % (self.ecva_wan2,self.asn),
                    "neighbor %s update-source GigabitEthernet1" % self.ecva_wan2,
                    "neighbor %s soft-reconfiguration inbound" % self.ecva_wan2,
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        self.step.genStep("Configure BGP & Neighbor on ECVA")
        self.configureBGP(self.sp1, routerID=self.router_id, asn=self.asn)
        self.configureBGPNeighbour(self.sp1, "wan2", self.vr2_gig1, asn=self.r_asn)

        time.sleep(140)

        self.step.genStep("Verify Neighbor BGP state on ECVA")
        self.verifyBGPNeighbourState(self.sp1)

        self.step.genStep("Verify if Mgmt Route is redistributed to VR2 over BGP")
        cmd = "show ip bgp neighbors %s received-routes" % self.ecva_wan2
        output = self.vrs[1]['vr_sess'].execute(cmd)
        self.step.genInfo("Verification on VR")
        self.step.genInfo(output)

        assert_true(self.mgmt_nw in output)

        self.step.genStep("Verify 'show rtm rib' output on ECVA has two routes to Mgmt IP ("
                          "%s) One Unknown & one OSPF Route." % self.mgmt_nw)

        output = self.spsessions[0].execute("show rtm rib")

        ospf_route = re.search(".*%s\s+%s\s+\d+/\s*(\d+)\s+OSPF "
                               "Inter\s+0\s+\d+" % (self.mgmt_nw_mask,self.vr1_gig1),output)
        assert_true(ospf_route,"OSPF Route Not seen on ECVA RTM RIB")

        self.step.genStep("Verify Unknown route AD is 255")
        admin_dis = re.search(".*%s\s+%s\s+0/\s*(\d+)\s+Unknown\s+0\s+\d+" % (
            self.mgmt_nw_mask,self.mgmt_ip),
                              output)
        ad = admin_dis.group(1)
        assert_true(int(ad) == 255)

        self.step.genStep("Restart Routerd Process")
        self.spsessions[0].execute(" pm process routerd restart ")
        time.sleep(100)

        self.step.genStep("Verify if Unknown route AD remains 255 after the routerd Restart.")
        output = self.spsessions[0].execute("show rtm rib")
        admin_dis = re.search( ".*%s\s+%s\s+0/\s*(\d+)\s+Unknown\s+0\s+\d+" % (
            self.mgmt_nw_mask,self.mgmt_ip), output)
        ad = admin_dis.group(1)

        assert_true(int(ad) == 255, "Route's Administrative Distance has changed after routerd"
                                    "restart. Expected :255 ,Actual: %s" %ad)

    def tearDown(self):
        self.step.genStep("Remove OSPF Configs on VR1")
        cmd_list = ["conf t",
                    "no router ospf 1",
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)

        self.step.genStep("Remove BGP Configs on VR2")
        cmd_list = ["conf t",
                    "no router bgp %s"% self.r_asn,
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        self.step.genStep("Remove OSPF Configs on ECVA")
        self.disableOSPF(self.sp1, routerID=self.router_id)
        self.step.genStep("Remove OSPF Configs on ECVA")
        self.disableBGP(self.sp1)








