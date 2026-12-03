import pytest
import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.test_verify_vrrp_CFD_VXOA_60156
]
class test_verify_vrrp_CFD_VXOA_60156(SystemVxoaVRRPTemp_2, SystemVxoaVRFTemp, TestCase):
    """
    vrrp
    CFD VXOA-60156, also covered YOCTOOS-346 issue.
    Update deployment with non default vrf
    One specific ip to try is <redacted-ip>/29 should be lan interface ip and next hop should be empty.
    Add vrrp ip <redacted-ip> and make sure peer appliance ping is working
    Add another non default vrf
    Make sure peer appliance ping is working
    author: Daneswari
    """

    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default"]
        # AppA lan0 -Red, AppB lan0 -Green, AppC lan0 -Green
        self.segs = [self.all_segments[0], self.all_segments[1], self.all_segments[1]]
        self.ifaces = self.drive_data['lan_ifaces']
        self.tgs_ip_to_add_dnat_rule = self.drive_data["tgs_ip"]
        #to run setup method present in SystemVxoaVRRPTemp_2 class which is common for all vrrp cases
        super(test_verify_vrrp_CFD_VXOA_60156, self).setUp()
        self.vrrp_ip = (lab_credentials.get('ip_0610')) #<redacted-ip>/29
        self.appB_lan0_ip = (lab_credentials.get('ip_0611')) #<redacted-ip>/29
        self.vrrp_ip_ecvc = self.drive_data['vrrp_ip'][3]
        self.dummy_seg = "Black"

    def configure_vrrp(self):
        self.step.genStep("configure overlay named test and apply it.")
        data = {"name": "test", "topology": {"topologyType": 1}, "match": {"acl": ""},
                "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                "wanPorts": {"primary": [], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                "useBackupOnBrownout": False, "trafficClass": "1", "boostTraffic": False, "overlayFallbackOption": 3,
                "internetPolicy": {"policyList": ["backhaul_via_overlay"]}, "lanDscp": "trust-lan", "wanDscp": "be",
                "zoneId": 0}
        overlay_id = postGmsRestSession(tail_url="gms/overlays/config", post_data=data)
        data_regions = {"1": {"0": {"name": "test", "id": 1,
                                    "topology": {"topologyType": 1, "hubs": [], "useRegions": False,
                                                 "externalHubs": []}, "match": {
                "overlayAcl": "{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                                    "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                                    "wanPorts": {"primary": ["1"], "backup": ["2"], "multiCrossConnect": {}},
                                    "bondingPolicy": 2, "useBackupOnBrownout": False, "trafficClass": "1",
                                    "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                                    "lanDscp": "trust-lan", "wanDscp": "be",
                                    "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                                       "localBreakout": {"primary": [], "backup": []}}, "zoneId": 0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=data_regions)
        self.step.genStep("apply overlay test on ecva,ecvb,ecvc")
        # apply_test_data={"1":["2.NE","0.NE","1.NE"]}
        # apply_test_data = {"1": self.nepks}
        apply_test_data = [{"nePk": self.nepks[0], "overlayId": overlay_id},
                           {"nePk": self.nepks[1], "overlayId": overlay_id},
                           {"nePk": self.nepks[2], "overlayId": overlay_id}]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_data)
        time.sleep(300)

        self.step.genStep("Configure vrrp on Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        data_ecvb = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                      "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": 130, "vipaddr": self.vrrp_ip,
                      "interface": "lan0", "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                      "vipowner": False, "vmac": ""}]
        appliancePostBySp("vrrp", data_ecvb, sp=self.sps[1])

        self.step.genStep("Configure vrrp on ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))
        data_ecvc = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                      "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": 129, "vipaddr": self.vrrp_ip_ecvc, # self.vrrp_ip,
                      "interface": "lan0", "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                      "vipowner": False, "vmac": ""}]
        appliancePostBySp("vrrp", data_ecvc, sp=self.sps[2])

        time.sleep(60)

    def validate_flow(self, segment):
        """

        :param segment:
        :return:
        """
        self.step.genStep("Ping from Appliance B to Appliance A")
        self.sendallTraffic(src=self.sps[1], dst=self.sps[0], dst_ip=self.tb_params['ecva-lan0-ip'], ping=False,
                            ping_sp=True, src_type='sp', dst_type='sp', seg=self.segs[1], use_only_seg=True)
        time.sleep(5)
        seg_id = self.get_segment_id(segment=segment)
        seg = segment + " (" + str(seg_id) + ")"
        expected_flow_details_sp = [ #ecva
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': seg
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': seg
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': "icmp"  # icmp
                 }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.appB_lan0_ip, dst_ip=self.tb_params['ecva-lan0-ip'], sp=self.sps[0], port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details_sp))
        assert_false(self.verifyFlowDetail(src_ip=self.appB_lan0_ip, dst_ip=self.tb_params['ecva-lan0-ip'], sp=self.sps[1],
                                  port=0, section='General', sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.appB_lan0_ip, dst_ip=self.tb_params['ecva-lan0-ip'], sp=self.sps[1],
                                  port=0, section='General', sub_section='Stats', flow_field="Inbound Ratio", value=''))
        self.abortTraffic(only_source=True)
        time.sleep(20)
    def add_seg(self, seg):
        """

        :param seg: seg name
        :return:
        """
        self.step.genStep("Add seg "+ seg)
        segment_data = {"name": seg}
        self.step.genInfo("Adding segment %s" % seg)
        postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
        self.step.genInfo("Waiting for VRF settings to get pushed to all appliances")
        time.sleep(90)  # waiting for vrf setting to get push to all appliances from orchestrator
    def del_seg(self,seg):
        '''

        :param seg_id:
        :return:
        '''
        seg_id = self.get_segment_id(seg)
        if seg_id:
            self.step.genStep("Delete seg " + seg)
            tail_url = GmsRestURL.VRF_SEGMENTS + "/" + str(seg_id)
            deleteGmsRestSession(tail_url)

    def test_verify_vrrp_CFD_VXOA_60156(self):
        #non default seg
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                               interfaces=[self.ifaces[0]],
                                               vrfs=[self.segs[1]])
        self.update_deployment_profile_vrf(self.sps[1], all_update=False, ip_update=True,
                                           interfaces=[self.ifaces[0]], vrfs=[self.segs[1]], zones=[self.default_list[0]],
                                           ips=[self.appB_lan0_ip],mask=[29], nexthop_update=True, next_hops=[""], zone_update=True)
        self.configure_vrrp()
        self.validate_flow(self.all_segments[1])
        #Add dummy seg
        self.add_seg(self.dummy_seg)
        self.validate_flow(self.all_segments[1])


    def tearDown(self):
        try:
            #Green to Red seg in ecvA appliance
            self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                               interfaces=[self.ifaces[0]],
                                               vrfs=[self.segs[0]])
            ##Restore IP in ecvB appliance
            #next_hops=tg_ip-<redacted-ip>
            self.update_deployment_profile_vrf(self.sps[1], all_update=False, ip_update=True,
                                               interfaces=[self.ifaces[0]], vrfs=[self.segs[1]], zones=[self.default_list[0]],
                                               ips=[self.tb_params['ecvb_lan0_ip']],mask=[24], nexthop_update=True, next_hops=[self.tb_params['tgb-eth1']], zone_update=True)
            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp("vrrp",data=[], sp=self.sps[1])
            appliancePostBySp("vrrp",data=[], sp=self.sps[2])
            self.del_seg(self.dummy_seg)
            self.abortTraffic(only_source=True)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)