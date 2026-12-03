import lab_credentials
import re
import time
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_bgp_as_path_in_route_selection,
    pytest.mark.test_bgp_as_path_in_route_selection
]

#@test(groups=["systemtest_bgp_as_path_in_route_selection", "test_bgp_as_path_in_route_selection"])
class test_vxoa_bgp_as_path_in_route_selection(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-79294: Use BGP AS_Path attribute in subnet sharing route selection
    author: Nithya Veluswamy
    Category/group: ROUTING
    Feature : ESW-1728 - BGP ROUTE SELECTION
    Supported version: <redacted-ip>+
    TE: TE-1425
    Test Steps:
    1. Create  WAN labels MPLS1 & MPLS2
    2. Apply MPLS1 on ECVA1 Wan0 & ECVB WAN0
    3. Apply MPLS2 on ECVB WAN2 & ECVC WAN2
    4. Configure default route on TGB1 pointing to mgmt IP
    5. Add a static route on TGB2 for <redacted-ip>/32 via Datapath Next hop
    6. Create BIO with WAN label MPLS1 MPLS2 & apply on ECVA1 & ECVB & ECVC
    8. Configure BGP 100 on ECVA1 and add neighbor VR5
    9. Configure BGP 150 on VR5,  & prepend AS path with route map 'Test'
    9. Configure BGP 200 on ECVB and add neighbor VR2
    10. Configure BGP 250 on VR2
    11. Create loopback1 on VR5 & VR1 with IP <redacted-ip>/32
    12. Verify BIO Tunnel status on ECVA1, ECVB & ECVC
    13. Verify BGP is 'ESTABLISHED' on ECVA1 & ECVC
    14. Enable subnet sharing on ECVA1, ECVB & ECVC
    15. Update BGP Subshare default routemap to allow BGP routes to be shared
    16. Send ping traffic from TGB1 to <redacted-ip>
    17. Verify Flow details on ECVB , if ECVC route (tunnel) should be taken which has shorter AS
        path compared to ECVA1 route where we have prepended AS Path.
    18. Delete VR2 & VR5 configs
    19. Remove BIO on ECVA1, ECVB, ECVC
    20. Unconfigure BGP on ECVA1, ECVB, ECVC
    21. Remove Route for <redacted-ip> on TGb1
    22. Remove Default Route on TGB2
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("######### Initializing variables ##########")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.sp3 = self.sps[3]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession = [ApplianceSession(x) for x in self.sps]
        self.vrs = createSpecificVRInfo(["VR2", "VR5"])
        self.flow_count = 1
        self.hostnames = self.drive_data["app_hostnames"]

        self.tgs_name = self.drive_data['tg_names']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_tg_sess = self.tgs[0]['tgsess']
        self.test_ip = (lab_credentials.get('ip_2374'))
        self.test_nw  = (lab_credentials.get('ip_2374') + "/32")
        self.tgb1_gw = self.tb_para["ecvb1-lan1-ip"]

        self.router_id=self.drive_data['router_id']
        self.asn = self.drive_data['as_no']
        self.vr5_gig1 = self.tb_para['VR5-g1']
        self.vr2_gig1 = self.tb_para['VR2-g1']
        self.ecva1_wan1 = self.tb_para['ecva1-wan1-ip']
        self.ecvc1_lan0 = self.tb_para['ecvc1-lan0-ip']
        self.ecvb1_lan1 = self.tb_para['ecvb1-lan1-ip']
        self.default_subsh_rtmap = self.drive_data['subsh_rtmap'][0]
        self.flow_src_ip = self.tb_para['tgb2-eth1']
        self.flow_index = 0

        self.gmsrest = GmsRest()

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        self.step.genInfo("VR Commands : %s " % cmd_list)
        list(map(lambda x: vrsess.execute(x), cmd_list))


    def applyBIO(self, BIO="Catchall", sps=None):
        """
        Apply overlays to appliances
        """
        self.step.genStep("Applying Overlay %s to Appliances" % BIO)
        if sps is None:
            sps = self.sps
        overlays = self.gmsrest.getOverlays()
        overlay_id = str([x for x in overlays if x['name'] == BIO][0]['id'])
        for host in self.hostnames:
            appliance_id = str(self.getApplianceID(host))
            self.gmsrest.addApplyOverlays(nepk=appliance_id, overlayid=overlay_id)
        self.step.genInfo("Overlay applied to appliances")
        self.step.genInfo("Waiting for Overlay to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Overlay %s applied to Appliances" % BIO)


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


    def test_vxoa_bgp_as_path_in_route_selection(self):

        self.step.genStep(" ########## Create  WAN labels MPLS1 & MPLS2 #######")
        self.step.genStep(" ########## Apply MPLS1 on ECVA1 Wan0 & ECVB #######")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sp1, lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sp2, lable="MPLS1", type="wan")

        self.step.genStep(" ########## Apply MPLS2 on ECVB WAN2 & ECVC WAN2 #######")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sp2, lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sp3, lable="MPLS2", type="wan")

        # self.step.genStep(" ########## Configure default route on TGB1 pointing to mgmt IP #######")
        # self.src_tg_sess.execute("ip route del default")
        # self.mgmt_gw = self.tb_para["mgmt-gw"]
        # self.src_tg_sess.execute("ip route add 0.0.0.0/0 via %s" % self.mgmt_gw)

        self.step.genStep(" ########## Add a static route on TGB1 for <redacted-ip>/32 via Datapath "
                          "Next hop #######")
        self.src_tg_sess.execute("ip route add %s via %s" % (self.test_nw,self.tgb1_gw))

        self.removeBIO()

        self.step.genStep(" ########## Create BIO with WAN label MPLS1 & apply on ECVA1 & ECVB #######")
        wan_label_id1 = self.get_label_id(label_names=["MPLS1"], int_type='wan')
        wan_label_id2 = self.get_label_id(label_names=["MPLS2"], int_type='wan')
        wan_label_id3 = self.get_label_id(label_names=["INET1"], int_type='wan')
        wan_label_id4 = self.get_label_id(label_names=["INET2"], int_type='wan')

        self.BIOdetail = {'name': "BIO",
                     'wanPorts': {"primary": wan_label_id1 + wan_label_id2, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": wan_label_id3, "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_BIO\":{\"entry\":{\"1000\":"
                                       "{\"permit\":true,\"comment\":\"\"}}}},\"options\":"
                                       "{\"merge\":true,\"delDependent\":true}}"}}


        self.step.genStep("######## Configure & Apply BIO 'BIO' ########")
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO="BIO",sps=[self.sp1,self.sp2,self.sp3])
        time.sleep(120)

        gms_internal_subnets = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS)
        self.step.genInfo("gms_internal_subnets is %s" % gms_internal_subnets)

        gms_internal_subnets["subnets"].append((lab_credentials.get('ip_2374') + "/32"))

        self.step.genInfo("Appended gms_internal_subnets is %s" % gms_internal_subnets)

        if (lab_credentials.get('ip_2374') + "/32") in gms_internal_subnets["subnets"]:
            self.step.genStep("Set the internal subnets.")
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, gms_internal_subnets)

        self.step.genStep(" ########## Configure BGP 100 on ECVA1 and add neighbor VR5 #######")
        self.step.genStep("Configure BGP & Neighbor on ECVA")
        self.configureBGP(self.sp1, routerID=self.router_id[0], asn=self.asn[0]) # <redacted-ip> & 100
        self.configureBGPNeighbour(self.sp1, "wan1", self.vr5_gig1, asn=self.asn[1]) # 150

        self.step.genStep(" ########## Configure BGP 150 on VR5,  & prepend AS path with route map "
                          "'Test' #######")
        cmd_list = ['conf t',
                    'interface loopback 1',
                    ('ip address %s 255.255.255.255') % self.test_ip,
                    'exit',
                    'route-map new permit 10',
                    'set as-path prepend 1 2 3',
                    'router bgp %s' % self.asn[1],
                    'redistribute connected',
                    'neighbor %s remote-as %s' % (self.ecva1_wan1,self.asn[0]),
                    'neighbor %s route-map new out' % self.ecva1_wan1]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list) # on VR5

        self.step.genStep(" ########## Configure BGP 200 on ECVC and add neighbor VR2 #######")
        self.configureBGP(self.sp3, routerID=self.router_id[2], asn=self.asn[2])  # <redacted-ip> & 200
        self.configureBGPNeighbour(self.sp3, "lan0", self.vr2_gig1, asn=self.asn[3])  # 250

        self.step.genStep(" ########## Configure BGP 250 on VR2 #######")

        cmd_list = ['conf t',
                    'interface loopback 1',
                    ('ip address %s 255.255.255.255') % self.test_ip,
                    'router bgp %s' % self.asn[3],
                    'bgp log-neighbor-changes',
                    'redistribute connected',
                    'neighbor %s remote-as %s' % (self.ecvc1_lan0,self.asn[2])]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)  # on VR2
        time.sleep(120)
        self.step.genStep(" ########## Create loopback1 on VR5 & VR2 with IP <redacted-ip>/32 "
                          "#######")

        self.step.genStep(" ########## Verify BIO Tunnel status on ECVA1, ECVB & ECVC #######")
        self.verifyTunnelsUpCount([self.spsession[0]], 2, loops=40, interval=20,
                                  passthroughinclude=False)
        self.verifyTunnelsUpCount([self.spsession[2]], 4, loops=40, interval=20,
                                  passthroughinclude=False)
        self.verifyTunnelsUpCount([self.spsession[3]], 2, loops=40, interval=20,
                                  passthroughinclude=False)

        self.step.genStep(" ########## Verify BGP is 'ESTABLISHED' on ECVA1 & ECVC #######")
        self.verifyBGPNeighbourState(self.sp1)
        self.verifyBGPNeighbourState(self.sp3)

        self.step.genStep(" ########## Enable subnet sharing on ECVA1, ECVB & ECVC #######")
        self.enableSubnetSharing_vrf(sps = [self.sp1,self.sp2,self.sp3])
        self.step.genStep(" ########## Update BGP Subshare default routemap to allow BGP routes to be shared #######")

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (self.default_subsh_rtmap, self.sp1['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.sp1)
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][2]]['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.sp1)

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (
            self.default_subsh_rtmap, self.sp2['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.sp2)
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][2]]['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.sp2)

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (self.default_subsh_rtmap, self.sp1['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.sp3)
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][2]]['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.sp3)

        # self.spsessions[0].execute(" rtmap default_rtmap_to_subsh 65535 set setstr metric:70,"
        #                            "action:permit")
        self.spsessions[3].execute(" rtmap default_rtmap_to_subsh 65535 set setstr metric:70,"
                                   "action:permit ")

        self.step.genStep((" ########## Send ping traffic from TGB1 to " + lab_credentials.get('ip_2374') + " #######"))
        self.src_tg_sess.execute("pkill ping")
        self.src_tg_sess.execute("ping %s -c 20" % self.test_ip)
        self.step.genStep(" ########## Verify Flow details on ECVB , if ECVC route (tunnel) should be "
                          "taken which has shorter AS path compared to ECVA1 route where we have "
                          "prepended AS Path. #######")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_fwsgen-ecvc_BIO'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'to_fwsgen-ecvc_BIO'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_src_ip
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.test_ip
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'to_fwsgen-ecvc_BIO'
             }
        ]

        self.step.genStep("###### Verifying flows ##########")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.test_ip,
                                          sp=self.sp2, port='0',
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details,
                                         loops=1))

        # Change Metric to 75
        self.spsessions[3].execute(" rtmap default_rtmap_to_subsh 65535 set setstr metric:75,"
                                   "action:permit ")

        time.sleep(50)
        self.src_tg_sess.execute("pkill ping")

        self.step.genStep((" ########## Send ping traffic from TGB1 to " + lab_credentials.get('ip_2374') + " #######"))
        self.src_tg_sess.execute("ping %s -c 20" % self.test_ip)
        self.step.genStep(" ########## Verify Flow details on ECVB , if ECVC route (tunnel) should be "
                          "taken which has shorter AS path compared to ECVA1 route where we have "
                          "prepended AS Path. #######")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_fwsgen-ecva1_BIO'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'to_fwsgen-ecva1_BIO'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_src_ip
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.test_ip
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': 'to_fwsgen-ecva1_BIO'
             }
        ]

        self.step.genStep("###### Verifying flows ##########")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.test_ip,
                                          sp=self.sp2, port='0',
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details,
                                         loops=1))




    def tearDown(self):
        self.step.genStep(" ########## Remove BIO on ECVA1, ECVB, ECVC  #############")
        self.removeBIO()
        self.step.genStep(" ########## Unconfigure BGP on ECVA1, ECVB, ECVC #############")
        self.disableBGP(sp=self.sp1)
        self.disableBGP(sp=self.sp2)
        self.disableBGP(sp=self.sp3)
        # self.step.genStep(" ########## Remove Route for <redacted-ip> on TGb1 #############")
        # self.src_tg_sess.execute("ip route del %s via %s" % (self.test_nw, self.tgb1_gw))
        # self.step.genStep(" ########## Remove Default Route on TG1 #############")
        # self.src_tg_sess.execute(" ip route del default")
        # self.src_tg_sess.execute("ip route add default via %s" % self.ecvb1_lan1)
        self.step.genStep(" ########## Remove BGP Configs on VR2 & VR5 #############")
        cmd_list = ["conf t",
                    "no router bgp %s" % self.asn[1],
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)
        cmd_list = ["conf t",
                    "no router bgp %s" % self.asn[3],
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)











