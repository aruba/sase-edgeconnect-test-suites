import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_41_verify_strict_ddos_threshold
]
class Test_41_Verify_Strict_DDOS_Threshold(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_41_Verify_Strict_DDOS_Threshold
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify Strict DOS threshold configuration
    Steps:
    1. Configure preset threshold as strict
    2. Send traffic to hit the thresholds and verify the min and max actions are executed
    Testcase Covered:
    1. Configure Strict DoS Thresholds and verify the same.
    2. Modify Strict DoS Threshold classification configuration and verify.
    3. Modify Strict DoS Threshold metric configuration and verify.
    4. Modify Strict DoS Threshold IP Protocol configuration and verify.
    5. Modify Strict DoS Threshold min value configuration and verify.
    6. Modify Strict DoS Threshold min action configuration and verify.
    7. Modify Strict DoS Threshold max value configuration and verify.
    8. Modify Strict DoS Threshold max action configuration and verify.
    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "strict_threshold"
        self.security_settings="3_way"
        self.preset_threshold_type = "strict"
        self.src_ip = (lab_credentials.get('ip_2050'))
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.dst_ip = self.testbed_params["TG2_DPIP"]
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.ol_name = "moderate_threshold"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.proto = 'tcp'
        pass

    def before(self):
        pass

    def test_41_verify_strict_ddos_threshold(self):
        self.init()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with strict threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg = self.tg_ses[1], dst_ip=self.dst_ip,
                                    t_type="flood", dst_port="80")
        time.sleep(20)
        self.verify_threshold_stats(sess= self.spsessions[0],src_ip = self.src_ip,zone_name=self.zone_name, seg_name=self.seg_name)
        '''flow = self.GetFlowWithVrfId1(netpk=self.nepk_list[0], src=self.testbed_params["TG2_DPIP"],
                                      dst=self.testbed_params["TG1_DPIP"], protocol="tcp", port="80")
        assert_true(flow)'''
        self.verify_firewall_log(sess=self.spsessions[0],src_ip = self.src_ip)

        self.tg_ses[1].execute('pkill hping3')

        protection_profile_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json= copy.deepcopy(protection_profile_json)
        for tid in protection_profile_json['profiles'][0]['tid']:
            self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
            self.classification = copy.deepcopy(self.drive_data['classification'])
            self.metric = copy.deepcopy(self.drive_data['metric'])
            self.protocol = copy.deepcopy(self.drive_data['protocol'])

            self.step.genInfo("Current max_action is %s "%protection_profile_json['profiles'][0]['tid'][tid]['max_action'])
            current_action = protection_profile_json['profiles'][0]['tid'][tid]['max_action']
            self.min_max_action.remove(current_action)
            new_max_action = random.choice(self.min_max_action)
            self.step.genInfo("New max_action is %s " %new_max_action)
            protection_profile_json['profiles'][0]['tid'][tid]['max_action'] = new_max_action
            new_min_action = random.choice(self.min_max_action)
            self.step.genInfo("Previous Min action is %s and New Min_action is %s " % (protection_profile_json['profiles'][0]['tid'][tid]['min_action'],new_min_action))
            protection_profile_json['profiles'][0]['tid'][tid]['min_action'] = new_min_action

            min_value_percent = round(random.uniform(0, 10), 17)
            max_value_percent = round(random.uniform(min_value_percent, 99), 15)

            self.step.genInfo('Min threshold percentage is %s, Max threshold percentage is %s'%(min_value_percent,max_value_percent))
            protection_profile_json['profiles'][0]['tid'][tid]['min_value_percent'] = min_value_percent
            protection_profile_json['profiles'][0]['tid'][tid]['max_value_percent'] = max_value_percent

            self.step.genInfo('Classification modification')
            self.step.genInfo("Current calssification is %s " % protection_profile_json['profiles'][0]['tid'][tid]['classification'])
            self.classification.remove(protection_profile_json['profiles'][0]['tid'][tid]['classification'])
            new_classification=random.choice(self.classification)
            self.step.genInfo("New calssification is %s"%new_classification)
            protection_profile_json['profiles'][0]['tid'][tid]['classification'] = new_classification

            self.step.genInfo('Metric modification')
            self.step.genInfo("Current metric is %s " % protection_profile_json['profiles'][0]['tid'][tid][
                'metric'])
            self.metric.remove(protection_profile_json['profiles'][0]['tid'][tid]['metric'])
            new_metric = random.choice(self.metric)
            self.step.genInfo("New metric is %s" % new_metric)
            protection_profile_json['profiles'][0]['tid'][tid]['metric'] = new_metric

            self.step.genInfo('IP Protocol modification')
            self.step.genInfo("Current protocol is %s " % protection_profile_json['profiles'][0]['tid'][tid][
                'protocol'])
            self.protocol.remove(protection_profile_json['profiles'][0]['tid'][tid]['protocol'])
            new_protocol = random.choice(self.protocol)
            self.step.genInfo("New protocol is %s" % new_protocol)
            protection_profile_json['profiles'][0]['tid'][tid]['protocol'] = new_protocol

            protection_profile_json['profiles'][0]['tid'][tid]['is_custom_type'] = True

            if protection_profile_json['profiles'][0]['tid'][tid]['classification'] == "aggregate":
                if protection_profile_json['profiles'][0]['tid'][tid]['max_action'] == "blacklist-source" or protection_profile_json['profiles'][0]['tid'][tid]['min_action'] == "blacklist-source":
                    self.step.genInfo("Black listing source is not supported for zone level")
                    self.min_max_action.remove('blacklist-source')
                    new_max_action = random.choice(self.min_max_action)
                    protection_profile_json['profiles'][0]['tid'][tid]['max_action'] = new_max_action
                    new_min_action = random.choice(self.min_max_action)
                    protection_profile_json['profiles'][0]['tid'][tid]['min_action'] = new_min_action

        protection_profile_json['profiles'][0]['discard_non_syn_tcp'] = True
        protection_profile_json['profiles'][0]['dpi_app_verify'] = True
        class_metric_proto_combo = []
        for tid in protection_profile_json['profiles'][0]['tid']:
            tid_class_metric_proto_combo = []
            clas = protection_profile_json['profiles'][0]['tid'][tid]['classification']
            metric= protection_profile_json['profiles'][0]['tid'][tid]['metric']
            proto= protection_profile_json['profiles'][0]['tid'][tid]['protocol']
            tid_class_metric_proto_combo = [clas,metric,proto]
            class_metric_proto_combo.append(tid_class_metric_proto_combo)

        orig_combo = copy.deepcopy(class_metric_proto_combo)
        for mat_list in class_metric_proto_combo:
            print(mat_list)
            class_metric_proto_combo.remove(mat_list)
            try:
                ind = class_metric_proto_combo.index(mat_list)
                if ind >= 0:
                    self.step.genInfo('Duplicate found %s at index %s' % (mat_list, ind))
                    new_index = orig_combo.index(mat_list)
                    new_protocol = random.choice([ele for ele in self.protocol if ele != mat_list[2]])
                    self.step.genInfo('Now protocol chosen is %s'%new_protocol)
                    protection_profile_json['profiles'][0]['tid'][new_index]['protocol'] = new_protocol
            except:
                self.step.genInfo("NO duplicate")


        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile_json)

        self.step.genInfo("Protection profiles modified")
        self.step.genInfo(protection_profile_json)

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)









