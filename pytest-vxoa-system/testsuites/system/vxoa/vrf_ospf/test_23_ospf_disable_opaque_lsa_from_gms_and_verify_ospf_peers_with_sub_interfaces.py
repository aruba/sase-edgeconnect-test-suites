import lab_credentials
import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_23_ospf_disable_opaque_lsa_from_gms_and_verify_ospf_peers_with_sub_interfaces
]
class test_23_ospf_disable_opaque_lsa_from_gms_and_verify_ospf_peers_with_sub_interfaces\
            (SystemVxoaOspfVrf, unittest.TestCase):
    """
    VXOA-61779 -New UI changes for BGP and OSPF Pages

    Disable "opaque lsa support" from GMS and verify OSPF multiple peers on sub_interfaces

    Test bed: SQA_Auto_VRF6, Appliance B
    OSPF enabled on lan1, lan1.10, lan1.20

    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[8]]  # using VR4, VR5 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.exp_rts_in_default_seg = self.vr4_static_rts
        self.exp_rts_in_red_seg = self.vr5_static_rts
        self.exp_rts_in_green_seg = self.vr9_static_rts
        self.default_seg_vr4 = self.vrs[0]
        self.red_seg_vr5 = self.vrs[1]
        self.green_seg_vr9 = self.vrs[2]
        self.vlan_ids = [10, 20]
        self.vlan_ips = [(lab_credentials.get('ip_2266')), (lab_credentials.get('ip_2271'))]
        self.vr_vlan_ips = [(lab_credentials.get('ip_2268')), (lab_credentials.get('ip_2272'))]
        self.vlan_nw = ['.'.join(x.split('.')[:-1] + ['0']) for x in self.vlan_ips]
        self.rtr_id = (lab_credentials.get('ip_2425'))
        self.app_b_dep = applianceGetBySp(RestURL.DEPLOYMENT, self.app_b)
        self.org_app_b_dep = copy.deepcopy(self.app_b_dep)
        self.reboot_cnt = 2
        self.ospf_on_vr = {
            '0': {
                'process_id': self.ospf_proc_id,
                'router_id': self.vr_g1_ips[3],  # VR4
                'redistribute': [['connected'],
                                 ['static']],
                'auth': [
                    [self.ospf_area, 'None', self.vr_intfs[0]]
                ],
                'network': [
                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area],
                    [self.vlan_ips[0], self.ospf_wildcard_mask, self.ospf_area],
                    [self.vlan_ips[1], self.ospf_wildcard_mask, self.ospf_area]
                ]
            }}
        self.vr4_vlan_conf = ["conf t", "interface {}".format(self.vr_intfs[0]+'.'+str(self.vlan_ids[0])),
                              "encapsulation dot1Q {}".format(str(self.vlan_ids[0])),
                              ("ip address {} 255.255.255.0").format(self.vr_vlan_ips[0]), "exit",
                              "interface {}".format(self.vr_intfs[0]+'.'+str(self.vlan_ids[1])),
                              "encapsulation dot1Q {}".format(str(self.vlan_ids[1])),
                              ("ip address {} 255.255.255.0").format(self.vr_vlan_ips[1]), "exit", "exit"]
        self.vr4_vlan_remove = ["conf t", "no interface {}".format(self.vr_intfs[0]+'.'+str(self.vlan_ids[0])),
                                "no interface {}".format(self.vr_intfs[0]+'.'+str(self.vlan_ids[1])), "exit"]

    def test_23_ospf_disable_opaque_lsa_from_gms_and_verify_ospf_peers_with_sub_interfaces(self):

        self.configureSubInterface(sp=self.app_b, json_data=self.app_b_dep, interface_name="lan1",
                                   vlan_ip=self.vlan_ips[0], vlan_id=self.vlan_ids[0],
                                   zone_id=0)
        self.configureSubInterface(sp=self.app_b, json_data=self.app_b_dep, interface_name="lan1",
                                   vlan_ip=self.vlan_ips[1], vlan_id=self.vlan_ids[1],
                                   zone_id=0)
        self.step.genStep("Configure vlan interfaces in VR: {}".format(self.vr_names[0]))
        for line in self.vr4_vlan_conf:
            self.vrs[0]['vr_sess'].execute(line)
        self.configOspfOnVR()
        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)

        self.step.genStep("Configure ospf peer on default segment with opaque LSA support disabled through GMS")
        self.configOspf(self.app_b, segment=self.default_segment, rtr_id=self.rtr_id, opaque_enable=False, gms=True)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4]+'.'+str(self.vlan_ids[0]), segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4]+'.'+str(self.vlan_ids[1]), segment=self.default_segment)


        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment,
                                                  neighbors=[self.vr_g1_ips[3], self.vr_vlan_ips[0],
                                                             self.vr_vlan_ips[1]]))
        self.step.genStep("Verify no opaque area for default segment in appliance".format(self.app_b['name']))
        assert_false(all(self.VerifyOSPF_opaque_support(self.app_b_session, segment="Default",
                                                        rtr_id=self.rtr_id, area="0")))

    def configureSubInterface(self, sp=None, json_data=None, interface_name=None,
                              vlan_ip=None, vlan_id=None, wanNexthop=None, zone_id=None, label=None):

        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = vlan_ip
                subInterface_data["mask"] = 24
                subInterface_data["vlan"] = vlan_id
                subInterface_data["subif"] = None
                if interface_name.startswith("wan"):
                    subInterface_data["wanNexthop"] = wanNexthop
                else:
                    subInterface_data["wanNexthop"] = ""
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = label
                if interface_name.startswith("wan"):
                    subInterface_data["maxBW"] = {"outbound": 4000}
                else:
                    subInterface_data["maxBW"] = {}
                subInterface_data["zone"] = zone_id
                self.step.genInfo("Sub Interface data: {}".format(subInterface_data))
                mIf["applianceIPs"].append(subInterface_data)
                self.step.genInfo(json_data)
                appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def tearDown(self):
        try:
            self.step.genInfo("Restore the config on {}".format(self.app_b['name']))
            appliancePostBySp(RestURL.DEPLOYMENT, self.org_app_b_dep, self.app_b)
            self.removeOspfOnVRs()
            for line in self.vr4_vlan_remove:
                self.vrs[0]['vr_sess'].execute(line)
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
