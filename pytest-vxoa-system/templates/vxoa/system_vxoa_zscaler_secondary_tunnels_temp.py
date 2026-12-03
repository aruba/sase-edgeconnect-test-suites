import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_zscaler_orchestration_temp import SystemZscalerOrchTemp
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemZscalerSecondaryTunnelsTemp(SystemZscalerOrchTemp, SystemVxoaVRFTemp, FlowsHelpers, object):
    """
    This is a template for zscaler secondary tunnels testcases.
    author: lab_user
    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        testbedname = os.environ['PYUNIT_TESTBED']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.sp4 = self.sps[3]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
        self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
        self.app_location = self.drive_data["app_location"]
        self.url1 = "https://" + self.flow_dst_ip1
        self.url2 = "https://" + self.flow_dst_ip2
        self.url3 = "https://" + self.flow_dst_ip3
        self.url4 = "https://" + self.flow_dst_ip4
        self.url5 = "https://" + self.flow_dst_ip5
        self.url6 = "https://" + self.flow_dst_ip6
        self.HA_apps = self.drive_data['HA_appliances']
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
        self.zs_appls = self.drive_data['zscaler_appliances']
        self.ports = self.drive_data['ports']
        self.loopback_orch = self.drive_data["loopback_orch"]
        self.loopback_orch_pool = self.loopback_orch[0]
        self.loopback_orch_label = self.loopback_orch[1]
        self.zscaler_subscription = self.drive_data["zscaler_subscription"]
        self.zscaler_cloud =  self.zscaler_subscription[0]
        self.zscaler_username = self.zscaler_subscription[1]
        self.zscaler_password = self.zscaler_subscription[2]
        self.zscaler_partnerkey = self.zscaler_subscription[3]
        self.zscaler_domain = self.zscaler_subscription[4]
        self.zscaler_polling_interval = self.zscaler_subscription[5]
        self.zscaler_primary_labels = self.drive_data["zscaler_primary_labels"]
        self.zscaler_backup_labels = self.drive_data["zscaler_backup_labels"]
        self.zscaler_secondary_labels = self.drive_data["zscaler_secondary_labels"]
        if self.zscaler_backup_labels == ['']:
            self.zscaler_backup_labels = []
        if self.zscaler_secondary_labels == ['']:
            self.zscaler_secondary_labels = []
        self.location_subnets = self.drive_data["location_subnets"]
        self.tgs_name = [self.traffic_src1, self.traffic_src2]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip=None
        self.dst_ip=None
        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond9114 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0406')))
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.beyond910 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1')
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.delayloss_int = self.drive_data["delay_loss_ints"]
        self.primary_z1 = "ThirdParty_Zscaler_" + self.zscaler_primary_labels[0] + "_Primary_Z1"
        self.primary_z2 = "ThirdParty_Zscaler_" + self.zscaler_primary_labels[0] + "_Primary_Z2"
        self.secondary_z1 = "ThirdParty_Zscaler_" + self.zscaler_secondary_labels[0] + "_Secondary_Z1"
        self.secondary_z2 = "ThirdParty_Zscaler_" + self.zscaler_secondary_labels[0] + "_Secondary_Z2"
        self.backup_z1 = "ThirdParty_Zscaler_" + self.zscaler_backup_labels[0] + "_Backup_Z1"
        self.backup_z2 = "ThirdParty_Zscaler_" + self.zscaler_backup_labels[0] + "_Backup_Z2"
        self.init()  # Testcase specific init will override this
	    #2410 E CamelBack Rd,Phoenix,Arizona,85016,US
        self.step.genInfo("Completed Initial setup")

    def verify_tunnel_status(self, sp=None, tunnels=None):
        if sp is None:
            sp = self.sp1
        if tunnels is None:
            tunnels = [self.primary_z1, self.primary_z2, self.secondary_z1, self.secondary_z2, self.backup_z1, self.backup_z2]
        for tunnel in tunnels:
            self.check_passthrough_tunnel_state(sps=[sp], tunnel=tunnel, expected_admin_status='up',
                                                expected_oper_status='Up - Active')

    def bringup_tunnels(self, tunnels=None):
        if not tunnels:
            tunnels = [self.primary_z1, self.primary_z2, self.secondary_z1, self.secondary_z2, self.backup_z1,
                       self.backup_z2]
        for tunnel in tunnels:
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=tunnel, state="up", thirdparty_tunnel=True)

    def verify_traffic(self):
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        self.flow_index = -1
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.primary_z1
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def verify_traffic_switchover(self):
        # Always interested in the last flow
        self.flow_index = -1
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.primary_z1
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down primary_labels[0] Primary_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.primary_z1, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.primary_z1, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.primary_z2
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down primary_labels[0] Primary_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.primary_z2, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.primary_z2, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.secondary_z1
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down secondary_labels[0] Secondary_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.secondary_z1, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.secondary_z1, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.secondary_z2
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down secondary_labels[0] Secondary_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.secondary_z2, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.secondary_z2, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.backup_z1
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down backup_labels[0] Backup_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.backup_z1, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.backup_z1, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        self.validate_http_traffic()
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.backup_z2
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring down backup_labels[0] Backup_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.backup_z2, state="down", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.backup_z2, expected_admin_status='down',
                                            expected_oper_status='Down')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet',
                            https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 60 seconds for flow entry to be available in Flows")
        time.sleep(60)
        self.validate_http_traffic(connection_expected=False)
        self.resetFlows(spsessions=[self.spsessions[0]])
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': "Policy Drop"
             }
        ]

        # Looks like it is taking time for this flow to appear in flow table
        success = False
        for i in range(5):
            try:
                assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
                success = True
                break
            except:
                time.sleep(30)
                continue
        if not success:
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                          port=self.ports[0], sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Now bringing back tunnels up in reverse sequence

        # Bring up backup_labels[0] Backup_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.backup_z2, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.backup_z2, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.backup_z2
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring up backup_labels[0] Backup_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.backup_z1, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.backup_z1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.backup_z1
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring up secondary_labels[0] Secondary_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.secondary_z2, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.secondary_z2, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.secondary_z2
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring up secondary_labels[0] Secondary_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.secondary_z1, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.secondary_z1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.secondary_z1
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring up primary_labels[0] Primary_Z2
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.primary_z2, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.primary_z2, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.primary_z2
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        # Bring up primary_labels[0] Primary_Z1
        self.change_tunnel_state(sp=self.sp1, tunnel_alias=self.primary_z1, state="up", thirdparty_tunnel=True)
        time.sleep(10)
        self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=self.primary_z1, expected_admin_status='up',
                                            expected_oper_status='Up - Active')
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1, curl_count=1)
        logging.info("Wait for 30 seconds for flow entry to be available in Flows")
        time.sleep(3)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.primary_z1
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, dst_domain=self.flow_dst_ip1,
                                  port=self.ports[0], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def configure_zscaler_interface_tunnel_settings(self, label_list=None, mode="ipsec"):
        for label in label_list:
            label_ids = self.get_label_id(label_names=label_list, int_type="wan")
        self.step.genStep("Configure tunnel mode to %s for labels %s" % (mode, label_list))
        data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING)
        logging.info("Current tunnel settings: %s\n" % data)
        for k, v in data.items():
            if k in label_ids:
                data[k]["mode"] = mode
        logging.info("Data being posted: %s\n" % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING, data)
