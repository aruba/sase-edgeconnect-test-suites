import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.systemtest_vrf_sanity_internet_flow,
    pytest.mark.test_ping_to_bridge_cfd_1432
]
class TestCFD1432PingToBridgeGroupInterfaceSlan0IsNotWorkingFromRemoteTg(SystemVrfSanityUsecasesTemp, TestCase):
    """
    VXOA-: <      >

    Validation
==========
ping has to be verified in the below cases
 ECV-A slan0 (non-default vrf) - ECV-B lan0 (non-default vrf)
 ECV-A slan0 (default vrf) - ECV-B lan0 (default vrf)

    author: Santhosh
    Test steps:
            1.Create bridge group.
            2.Add lan interface to bridge group to create Slan0 interface.
            3.Enable Routing Segmentation (VRF) and Add segment
            4.Add BIO and Apply BIO to all appliances.
            5.Enable Subnet sharing.
            6.Enable VRF and Create VRF.
            7.Apply VRF to slan0 interface on ECV-A and lan0 interface on ECV-B.
            8.Ping Tga1 eth interface from Tgc1 -when Both lan segments are in Default.
            9.Ping Tga1 eth interface from Tgc1 -when Both lan segments are in Non-Default.
            10.Delete slan0 interface from Deployment.
            11.Delete Bridge group.
            12.Delete segments and BIO.
            13.Disable VRF.
            14.Add lan2 interface to Deployment.


    Support From: 9.6.0+
    """
    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sys_mode = getSystemMode(self.spsessions[0])
        appa_json_data = applianceGet(RestURL.DEPLOYMENT)
        self.appa_orig_dp_data = copy.deepcopy(appa_json_data)
        appb_json_data = applianceGet(RestURL.DEPLOYMENT, other_app='yes')
        self.appb_orig_dp_data = copy.deepcopy(appb_json_data)
        self.proto = 'icmp'
        self.all_segments = self.drive_data["all_segments"]
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.all_segments = self.drive_data['all_segments']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.default_list = ["Default", "Default"]
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.vrf_init()
        self.enable_vrf()
        self.createBIO_vrf()
        self.BIO1 = self.drive_data["BIO"][0]
        self.applyBIO(BIO=self.BIO1, sps=[self.sps[0], self.sps[1], self.sps[2], self.sps[3]])
        self.seg_id = self.get_segment_id(segment="red")
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.enableSubnetSharing_vrf(sps=self.sps)
        self.interface_slan0 = [self.apply_vrf_interface1]
        self.interface_lan0 = [self.apply_vrf_interface2]
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.allspsessions = self.spsessions
        self.traffic_src1 = self.drive_data["traffic_src"][0]
        self.traffic_dst1 = self.drive_data["traffic_dst"][0]
        self.flow_src_ip1 = self.drive_data["flow_src_ip"][0]
        self.flow_dst_ip1 = self.drive_data["flow_dst_ip"][1]
        self.vrfs = ["red"]
        self.zones = ["Default"]
        self.src_segment = "red"
        self.dst_segment = "red"
        self.testbed_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_names = ["tga2","tgc1"]
        self.tgs = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.step.genInfo(self.tgs)
        self.TGc1 = self.drive_data['TGc1']
        self.tg = session.Traffic_Generator({'mgmt_addr':self.TGc1[0], 'login':self.TGc1[1], 'password':self.TGc1[2]})
        self.src_ip = self.testbed_params["autovrf-tgc1-eth1"]
        self.dst_ip = self.testbed_params["autovrf-tga2-eth1"]
        self.dst = self.dst_ip
        self.slan_if_ip = self.drive_data["slan_interface_ip"][0]
        self.nh_ip = self.drive_data["slan_nh_ip"][0]
        self.AllAppsNe = self.getApplianceID()
        self.app_ne = self.AllAppsNe[self.sps[0]["name"]]
        if_rtr = 'rtr2'
        self.step.genStep('Deleting any existing interface %s from Deployment' % if_rtr)
        self.spsessions[0].execute('no system router %s' % if_rtr)
        time.sleep(10)
        self.step.genStep('Configuring Bridge Group on Appliance ECVA')
        self.configureBridgeGrouponApplianceA(intf="slan0", port="lan2",sp=self.sps[0] )
        time.sleep(60)
        self.step.genStep('Adding interface slan0 to Deployment')
        self.configureSlan0(interfaceName='slan0')
        time.sleep(60)

    def configureBridgeGrouponApplianceA(self,intf,port,sp,side="lan"):
            bg_json_data = applianceGetBySp(RestURL.BRIDGE_GROUP, sp)
            self.step.genInfo(bg_json_data)
            self.step.genInfo("configuring Bridge Group on APPLIANCE ECVA")
            new_interface_data = {
                intf: {
                    "admin": True,
                    "comments": "",
                    "mtu": 1500,
                    "portlist": port
                }
            }
            self.step.genInfo(new_interface_data)
            self.step.genInfo(bg_json_data)
            appliancePostBySp(RestURL.BRIDGE_GROUP, new_interface_data, sp)
            time.sleep(30)


    def configureSlan0(self, interfaceName='slan0'):
        if_rtr = 'rtr2'
        self.step.genStep('add interface %s to Deployment' % interfaceName)
        self.spsessions[0].execute('system router %s create interface %s lan' % (if_rtr, interfaceName), timeout=60)
        self.spsessions[0].execute('system router %s ip %s /24 nexthop %s' % (if_rtr, self.slan_if_ip, self.nh_ip), timeout=60)
        self.spsessions[0].execute('write memory', timeout=60)

    def getApplianceID(self, sp_name=None):
        self.step.genStep("Get appliance ID")
        appliance_json = getGmsRestSession(GmsRestURL.APPLIANCE)
        app_ne = {}
        for appliance in appliance_json:
            app_ne[appliance['hostName']] = appliance['id']
        self.step.genInfo("Appliance NE ID: %s" % app_ne)
        if sp_name:
            return app_ne.get(sp_name)
        return app_ne

    def test_tc01_ping_slan0_interface_default_and_non_default_segment(self):
        self.step.genStep('Ping Tga1 eth interface from Tgc1 -when Both lan segments are in Default')
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_src_ip1},
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.flow_dst_ip1},
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': "icmp"}
        ]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(10)
        self.validate_ping_traffic()
        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,section='General', sub_section='Stats', flow_field="Outbound Ratio",value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,section='General', sub_section='Stats', flow_field="Inbound Ratio", value=''))
        self.step.genInfo("changing default segment to non default segment in both the appliances")
        self.step.genStep('Ping Tga1 eth interface from Tgb1 -when Both lan segments are in Non-Default')
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interface_slan0, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interface_lan0, vrfs=self.vrfs, zones=self.zones)
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.flow_src_ip1},
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.flow_dst_ip1},
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': "icmp"}
        ]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(10)
        self.validate_ping_traffic()
        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,section='General', sub_section='Stats', flow_field="Outbound Ratio",value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,section='General', sub_section='Stats', flow_field="Inbound Ratio",value=''))


    def tearDown(self):
        self.step.genStep('Delete slan0 interface from Deployment')
        if_rtr = 'rtr2'
        self.spsessions[0].execute('no system router %s' % if_rtr)
        time.sleep(10)
        self.step.genStep('Deleting Bridge Group on Appliance ECVA')
        slan0 = 'slan0'
        bg_json_data = applianceGetBySp(RestURL.BRIDGE_GROUP, self.sps[0])
        self.step.genInfo(bg_json_data)
        del_interface_data = {
            slan0: {
                "admin": False,
                "comments": "",
                "mtu": 1500,
                "portlist": ""
            }
        }
        self.step.genInfo(del_interface_data)
        appliancePostBySp(RestURL.BRIDGE_GROUP, del_interface_data, self.sps[0])
        time.sleep(30)
        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.removeBIO()
        self.step.genStep('Adding interface lan2 to Deployment')
        self.spsessions[0].execute('system router %s create interface lan2 lan' % if_rtr, timeout=5)
        self.spsessions[0].execute('system router %s ip %s /24 nexthop %s' % (if_rtr, self.slan_if_ip, self.nh_ip),
                                   timeout=30)
        self.spsessions[0].execute('write memory', timeout=60)
        try:
            self.step.genStep('Close Appliance sessions')
            for sess in self.allspsessions:
                if hasattr(sess, "close") and callable(sess.close):
                    sess.close()
            # self.step.genStep('Close TG sessions')
            for tg in getattr(self, "tgs", []):
                if hasattr(tg, "close") and callable(tg.close):
                    tg.close()
        except Exception as e:
            self.step.genInfo("Error during session close: %s" % e)