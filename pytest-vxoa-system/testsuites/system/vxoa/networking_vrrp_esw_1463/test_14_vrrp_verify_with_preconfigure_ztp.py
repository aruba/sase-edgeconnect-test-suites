import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_14_vrrp_verify_with_preconfigure_ztp
]
class test10VrrpVerifyWithPreconfigureZtp(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with Link Local Ip Address
        2. Configure VRRP on ECVB
        3. Create Pre-Config File and Verify it
        4. Remove ECVA From the Orch
        5. Approve ECVA back again and Verify the Pre-Config is getting applied or not
        6. Verify the end to end traffic

    Jira Id :-- VXOA-79799
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.temp_vlan_ip = self.drive_data['temp_vlan_ip_range'][0]
        self.temp_vlan_id = self.drive_data['temp_vlan_id'][0]
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.template_name = self.drive_data['template_name'][0]
        self.pre_config_data = self.drive_data['pre_config_data'][0]
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'}
        ]

    def test_14_vrrp_verify_with_preconfigure_ztp(self):
        self.step.genStep("Update Deployment for ecva and ecvb")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                       ips=[self.ecva_lan0_temp_ip])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                       ips=[self.ecvb_lan0_temp_ip])


        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.backup_prirority))
        self.step.genStep("Create Preconfig File & Verify it on ECVA")
        self.appliance_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.serial_num = ''
        for x in self.appliance_data:
            if x['id'] == self.sp_nepk[0]:
                self.serial_num = x['serial']
        self.ser_n = self.serial_num
        self.serial_num = self.serial_num.replace("-","")
        preconfigdata = {
            "name": self.template_name ,
            "serialNum": self.serial_num,
            "tag": "",
            "comment": "",
            "autoApply": True,
            "configData": self.pre_config_data
        }

        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        self.preconfigId = id['id']
        time.sleep(10)
        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)[
            "completionstatus"]
        assert_false(complitionStatus)

        self.step.genStep("Remove ECVA from Orch")
        self.removeAppliancesFromOrch(nepks = self.sp_nepk[0])
        time.sleep(30)
        portal_data = {
            "account": self.tb_params['PORTAL_ACCOUNT'],
            "accountKey": self.tb_params['PORTAL_ACCOUNT_KEY'],
            "group": "",
            "site": ""
        }
        response = appliancePostBySp(RestURL.SPPORTAL_REGISTER, portal_data, self.sps[0])
        self.step.genStep("Approve the ECVA Appliance")
        self.approveAppliance(serial_no =self.ser_n)
        time.sleep(60)
        self.step.genStep("Verify the Template Status is finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)[
            "completionstatus"]
        assert_true(complitionStatus)

        self.step.genStep("Verify that PreConfig Data is Applied Successfully")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]
        assert_true(self.ecva_vrrp_state['desc'] == 'vrrp with preconfig' ,"PreConfig is not getting applied on ECVA")

        self.step.genStep("Verify end to end traffic")
        self.send_traffic(src_sess=self.tgs['tgsess'], dst_ip=self.tb_params['TG2_DPIP'])
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Bring down the lan0 interface of the ECVA & Verify the traffic switchover")
        self.spsessions[0].execute("interface lan0 shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(20)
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
            self.abortTraffic(only_source=True)
            self.step.genStep("Delete Template")
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def removeAppliancesFromOrch(self,nepks):
        deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % nepks)
        time.sleep(30)

    def approveAppliance(self,serial_no =None):
        discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        if discovered == []:
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        for app in discovered:
            if serial_no in app['applianceInfo']['serial'] :
                sp_id = app['id']
                postGmsRestSession("appliance/rediscoverAppliance?id=%s" % sp_id, {})
        time.sleep(120)