import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_11_vrrp_verify_vrrp_by_template_config
]
class test11VrrpVerifyVrrpByTemplateConfig(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with link-local IP Address and segments
        2. Create a Template with VRRP Config
        3. Configure VRRP when LAN Interfaces are configured with link local IP
        4. Apply the Template on ECVA & ECVB
        5. Shutdown master vrrp router interface and verify if traffic is switched to backup router

    Jira Id :-- VXOA-79796
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.segments_used = self.drive_data['all_segments']
        self.zones_used = self.drive_data['all_zones']
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': 'Default'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.segments_used[0]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.segments_used[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}
        ]
        self.tgc_subnet = self.get_network_address(self.tb_params['ecvc-lan0-ip'],'24')
        self.expected_temp_data = {
            "holddown": "30",
            "advTimer": "5",
            "priority": "127"
        }
        self.template_name = self.drive_data['template_name'][0]

    def test_11_vrrp_verify_vrrp_by_template_config(self):
        self.step.genStep("Update Deployment for ecva and ecvb")
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,ip_update=True,
                                           ips=[self.ecva_lan0_temp_ip], interfaces=['lan0'],
                                           vrfs=[self.segments_used[0]], zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, interfaces=['lan0'],ip_update=True,
                                           ips=[self.ecvb_lan0_temp_ip], vrfs=[self.segments_used[0]],
                                           zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[0]], zone_update=True)
        time.sleep(60)
        self.step.genStep("Create a Template for VRRP Config")
        self.create_template(temp_name=self.template_name , temp_data = self.expected_temp_data)

        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=0,vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.master_prirority))
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.backup_prirority))
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(45)
        self.step.genStep("Apply the Template to ECVA & ECVB")
        self.apply_template(temp_name=self.template_name, appliance_nepk=self.sp_nepk)
        time.sleep(15)
        self.step.genStep("Verify that latest Vrrp Data matches Template Data")
        self.ecva_vrrp_data = self.getVRRPByRest(sp=0)[0]
        assert_true(self.expected_temp_data['holddown'] == str(self.ecva_vrrp_data['holddown']),
                    "ECVA Vrrp Config doesn't match the Template Data")
        assert_true(self.expected_temp_data['advTimer'] == str(self.ecva_vrrp_data['adv_timer']),
                    "ECVA Vrrp Config doesn't match the Template Data")
        assert_true(self.expected_temp_data['priority'] == str(self.ecva_vrrp_data['priority']),
                    "ECVA Vrrp Config doesn't match the Template Data")
        self.ecvb_vrrp_data = self.getVRRPByRest(sp=1)[0]
        assert_true(self.expected_temp_data['holddown'] == str(self.ecvb_vrrp_data['holddown']),
                    "ECVB Vrrp Config doesn't match the Template Data")
        assert_true(self.expected_temp_data['advTimer'] == str(self.ecvb_vrrp_data['adv_timer']),
                    "ECVB Vrrp Config doesn't match the Template Data")
        assert_true(self.expected_temp_data['priority'] == str(self.ecvb_vrrp_data['priority']),
                    "ECVB Vrrp Config doesn't match the Template Data")

        self.step.genStep("Enabling Subnet Sharing")
        self.enableSubnetSharing_vrf()

        self.step.genStep("Shutdown master vrrp router interface and verify if traffic is switched to backup router")
        self.step.genInfo("Send traffic")
        self.send_traffic(src_sess=self.tgs['tgsess'], dst_ip=self.tb_params['TG2_DPIP'])
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],
                              dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Bring down the lan0 interface of the ECVA & Verify the traffic switchover")
        self.spsessions[0].execute("interface lan0 shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(60)
        self.verify_flows(sp=self.sps[1], src_ip=self.tb_params['TG8_DPIP'],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)
        self.spsessions[0].execute("no interface lan0 shut")
        self.abortTraffic(only_source=True)

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shut")
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecva-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecvb-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, zone_update=True, zones=['Default'],
                                               interfaces=["lan0"], vrfs=['Default'])
            self.abortTraffic(only_source=True)
            self.step.genStep("Remove Template from Appliances & Delete it")
            self.delete_template(temp_name=self.template_name, appliance_nepk=self.sp_nepk)
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def create_template(self,temp_name='Test',temp_data=None):
        self.step.genStep('Create a template')
        json_data = '''{
                  "name": "%s",
                  "templates": [
                    {
                      "name": "",
                      "valObject": "object"
                    }
                  ]
                }''' % (temp_name)
        json_data = json.loads(json_data)
        postGmsRestSession(GmsRestURL.TEMPLATE_CREATE, json_data)
        time.sleep(20)
        self.step.genStep('Add vrrp template in newly created template')
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % temp_name, ["vrrp"])

        self.step.genStep("Add Vrrp config in the vrrp template")
        json_data = {
                        "name": temp_name,
                        "comment": "",
                        "templates": [
                                        {
                                        "name": "vrrp",
                                        "valObject": {
                                                "admin": "Up",
                                                "holddown": temp_data['holddown'],
                                                "advTimer": temp_data['advTimer'],
                                                "priority": temp_data['priority'],
                                                "version": 2,
                                                "preempt": False,
                                                "auth": ""
                                            }
                                        }
                                    ]
                        }
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % temp_name, json_data)

    def apply_template(self,temp_name='Test' , appliance_nepk = None):
        for x in appliance_nepk:
            json_data = {
                    "templateIds": [
                        temp_name
                    ]
                 }
            postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % x, json_data)

    def delete_template(self,temp_name='Test',appliance_nepk=None):
        self.step.genStep(f"Deleting {temp_name} Template")
        for x in appliance_nepk:
            json_data = {
                    "templateIds": [
                    ]
                 }
            postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % x, json_data)
        deleteGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % temp_name)