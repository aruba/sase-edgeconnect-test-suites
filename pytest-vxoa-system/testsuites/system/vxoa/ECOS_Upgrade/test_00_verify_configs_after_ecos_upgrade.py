import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

# minversion = pytest.mark.skipif(
#     os.environ['VXOA_BRANCH']>"<redacted-ip>", reason="lower version"
# )



pytestmark = [
    pytest.mark.test02_verify_configs_after_ecos_upgrade,
    pytest.mark.ECOS_Upgrade
]
class TEST02VerifyConfigsAfterUpgrade(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: ECOS Upgrade Testing.

    """
    #minversion = unittest.skipIf(os.environ['VXOA_BRANCH'] < "<redacted-ip>","lower version")

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        # self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]
        # self.legacy_feature=compareApplianceVersion(self.allspsessions[0], "<redacted-ip>")

    # @minversion
    # def test02_verify_configs_after_ecos_upgrade(self):
    #
    #     self.verify_features_after_upgrade_to_release_version()
    # def test_dummy(self):
    #     logerr.info("pass")
    # def verify_features_after_upgrade_to_release_version(self):
    #     if self.base_vxoa_version >= "<redacted-ip>_90052":
    #         self.step.genStep('verfiy config supported from <redacted-ip>')
    #         self.verifying_legacy_features()
    #         #covers all the legacy features
    #     if  self.base_vxoa_version >= "<redacted-ip>_90185":
    #         self.step.genStep('verfiy config supported from <redacted-ip>')
    #         #verify release specific features
    #
    #     if self.base_vxoa_version >= "<redacted-ip>_90353":
    #         self.step.genStep('verfiy config supported from <redacted-ip>')
    #         # verify release specific features

        # it continues as specfic features added will be added on each release


    def test01_lan_ospf_state(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('LAN ospf with default segment')
        self.verify_ospf_state(sp=self.sps[0],interface='lan2',appliance_nw=(lab_credentials.get('ip_1993')),neighbour_nw=(lab_credentials.get('ip_1904')),vr_sess=self.vrs[0]['vr_sess'])

    def test02_wan_ospf_state(self):
        self.sps_name = ['ecvc2']
        self.vrs_name = ['VR5']
        self.init()
        self.step.genStep('WAN ospf with default segment on ecvc2')
        self.verify_ospf_state(sp=self.sps[0],interface='wan0',appliance_nw=(lab_credentials.get('ip_1997')),neighbour_nw=(lab_credentials.get('ip_1998')),appliance_nw_denied=True,vr_sess=self.vrs[0]['vr_sess'])

    def test03_bgp_state_default_segment(self):
        self.sps_name = ['ecva2']
        self.vrs_name = ['VR3']
        self.init()
        self.step.genStep('LAN BGP with default segment')
        self.verify_bgp_state(sp=self.sps[0],session=self.allspsessions[0],nbr_ip =(lab_credentials.get('ip_1903')),local_ip=(lab_credentials.get('ip_1902')),
                                  denied_nw=(lab_credentials.get('ip_1993') + '/24'),vr_sess=self.vrs[0]['vr_sess'],advertised_nw=(lab_credentials.get('ip_2200')))
    def test04_vrrp_with_traffic_test(self):
        self.sps_name = ['ecvb1','ecvb2']
        self.init()
        self.step.genStep('VRRP test with traffic on ecvb1/2')
        self.verify_vrrp_with_traffic_test()
    def test05_ospf_state_non_default_segment(self):
        self.sps_name = ['ecvd1']
        self.init()
        self.step.genStep('LAN ospf with non-default segment on ecvd1')
        self.verify_ospf_state(sp=self.sps[0], segment='blue', interface='lan0')
    def test06_bgp_state_non_default_segment(self):
        self.sps_name = ['ecvd1']
        self.vrs_name = ['VR7']
        self.init()
        self.step.genStep('LAN BGP with non-default segment on ecvd1')
        self.verify_bgp_state(sp=self.sps[0], session=self.allspsessions[0], nbr_ip=(lab_credentials.get('ip_2002')),vr_sess=self.vrs[0]['vr_sess'],
                              local_ip=(lab_credentials.get('ip_2001')),inbound_denied_ip=(lab_credentials.get('ip_3061')),advertised_nw=(lab_credentials.get('ip_2000')))
    def test07_inter_zbf_ping_on_default_segment(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genStep('inter ZBF ping on defualt to non default segment on ecva2')
        self.verify_inter_zbf_ping_on_default_segment( sp=self.sps[0])
    def test08_bgp_state(self):
        self.sps_name = ['ecva1']
        self.vrs_name = ['VR2']
        self.init()
        self.step.genStep('LAN BGP over VTI on ecva1')
        self.verify_bgp_state(sp=self.sps[0],session=self.allspsessions[0], nbr_ip=(lab_credentials.get('ip_2936')),vr_sess=self.vrs[0]['vr_sess'],
                              local_ip=(lab_credentials.get('ip_2937')),inbound_denied_ip=(lab_credentials.get('ip_2914')))
    def test09_inter_segment_nat(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genStep('Intersegment NAT Tga2 --- ecva2 --- ecvd1 --- Tgd1')
        self.verify_inter_segment_nat(sp=self.sps[0])
    def test10_segmentation(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genStep('segmentation Tga2 --- red--ecva2 --- ecvc1--red --- Tgc1')
        self.verify_segmentation(sp=self.sps[0])
    def test11_logging_on_remote_syslog_server(self):
        self.sps_name=['ecva2']
        self.tgs_name = ['TGA2']
        self.init()
        self.step.genStep('verify log on TGA2 from ECVA2')
        self.verify_log_remote_syslog_server(session= self.tgs[0]['tgsess'],sp=self.sps[0])
    def test12_NAT_of_internet_traffic(self):
        self.sps_name = ['ecve1']
        self.init()
        self.step.genStep(('Interface NAT Tge1 ----ecve1 --' + lab_credentials.get('ip_0385')))
        self.verify_NAT_of_internet_traffic(sp=self.sps[0])
    def test13_appliance_regioons(self):
        self.appliance_regioons = [['eupval-ecva1', 'Bangalore'], ['eupval-ecva2', 'Bangalore'],
                                   ['eupval-ecvb1', 'Delhi'],
                                   ['eupval-ecvb2', 'Delhi'], ['eupval-ecvc1', 'Mumbai'], ['eupval-ecvc2', 'Mumbai'],
                                   ['eupval-ecvd1', 'Brazil'], ['eupval-ecve1', 'US']]
        self.init()
        self.step.genStep('Verify  Regions  after upgrade')
        self.verify_appliance_regioons(appliance_regioons=self.appliance_regioons)

    def test14_SAAS_NAT_of_internet_traffic(self):
        self.sps_name = ['ecvb2']
        self.init()
        self.step.genStep('Verify SaaS NAT policy configured in ECVB2 works after upgrade')
        self.verify_SAAS_NAT_of_internet_traffic(sp=self.sps[0])




    def test15_verify_dns_proxy_with_traffic(self):
        self.sps_name=['ecva1']
        self.tgs_name = ['TGA1']
        self.init()
        self.step.genStep('Verify DNS proxy on Tga --- ecva1')
        self.verify_dns_proxy_with_traffic(sp=self.sps[0], session=self.tgs[0]['tgsess'])

    def test16_a_dhcp_server(self):
        self.sps_name = ['ecvb1']
        self.tgs_name = ['TGB1','TGB2']
        self.init()
        self.step.genStep(
            'Verify DHCP server Client and Lease on ECVB1 lan0 interface as server and 2.	Clients are TGB1, TGB2')
        self.verify_dhcp_server()

    def test25_dhcp_failover(self):
        self.sps_name = ['ecvb2','ecvb1']
        self.tgs_name = ['TGB1', 'TGB2']
        self.init()
        self.step.genStep('DHCP Failover configured on ECVB1 to ECVB2')
        self.verify_dhcp_failover()
    def test26_dhcp_relay(self):
        self.sps_name = ['ecvb2']
        self.tgs_name = ['TGB3']
        self.init()
        self.step.genStep('DHCP server configured on TGE1 ,Relay is on ECVB2 lan2 interface Tgb3')
        self.verify_dhcp_realy()
    def test17_firewall_modes(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1','TGB3']
        self.init()
        self.step.genStep('Firewall Mode test')
        self.verify_firewall_mode()

    def test18_hub_spoke_routes(self):
        self.step.genStep('Verify post upgrade the LAN/WAN subnets are shared from Spokes to Hub via sp tunnels(Routes)')
        self.sps_name = ['ecvd1']
        self.init()
        self.verify_subnets_are_shared_from_Spokes_to_Hub()

    def test19_best_internet_breakout(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1']
        self.init()
        self.step.genStep('Best Internet Link choice')
        self.sendallTraffic(src_ip=self.tb_params['TGE1-ETH1'], dst_type='internet', src='TGE1', internet_ip=(lab_credentials.get('ip_0385')))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'default'
             },
            {'section': 'Internet',
             'sub_section': 'Internet',
             'flow_field': 'Best internet link choice reason',
             'value': '(0x1):MOS'
             }
        ]
        logger.info(expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="0", sp=self.sps[0],
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def test20_public_ip_discovery(self):
        self.sps_name = ['ecva1']
        self.init()
        self.step.genStep('Public IP Discovery on Ecva1 ')
        out_rest = applianceGetBySp(RestURL.NETWORK_INTERFACES, self.sps[0])
        flag=False
        for interface in out_rest["ifInfo"]:
            if interface['ifname'] == "wan2" and interface['publicIp'] != "":
                self.step.genStep('wan2 -> %s' % interface['publicIp'])
                flag=True
                break
        assert_true(flag,'no public ip discovered')
        try:
            logging.info("Verify tunnel to_eupval-ecvb1_INET1-INET1 is up after Public IP Discovery ." )
            state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvc1_INET1-INET1 summary")
            assert_true("Up - " in state)
        except Exception:
            raise
    def test21_shaper_config(self):
        self.sps_name = ['ecva1']
        self.init()
        inbound_shaper='UNUSED                  10  10.00         5'
        inbound_shaper1='UNUSED1                  9  90.00         9'
        outbound_shaper='UNUSED9                  9  90.00        10'
        state = self.allspsessions[0].execute("show shaper")
        assert_true(inbound_shaper in state,"inbound shaper  not found")
        assert_true(inbound_shaper1 in state, "inbound shaper1  not found")
        assert_true(outbound_shaper in state, "outbound shaper  not found")

    def test22_snmp_agent_and_trap(self):
        self.sps_name = ['ecve1','ecvb2']
        self.tgs_name=['TGE1']
        self.init()
        self.step.genStep('snmp agent tests')
        out1=self.tgs[0]['tgsess'].execute('snmpget -v 1 -c public %s sysDescr.0' % self.tb_params['ECVE1-MGMT0'])
        self.step.genStep(out1)
        assert_true('Ecorg Systems, Inc. ECV Linux eupval-ecve1' in out1,"error in snmpget")
        snmp_cmd=' snmpget -v3  -l authPriv -u admin -a SHA -A 123456789101112131415 -x AES -X 123456789101112131415 %s sysUpTime.0' % self.tb_params['ECVE1-MGMT0']
        out2 = self.tgs[0]['tgsess'].execute(snmp_cmd)
        self.step.genStep(out2)
        assert_true('sysUpTimeInstance = Timeticks:' in out2, "error in snmpget sysUpTimeInstance")
        self.step.genStep('snmp trap tests')
        try:
            snmp_cmd1=("snmptrap -v 2c -c public " + lab_credentials.get('ip_1995') + " '' SNMPv2-MIB::coldStart SNMPv2-MIB::sysName.0 s 'MyDevice'")
            out1 = self.tgs[0]['tgsess'].execute(snmp_cmd1)
            assert_true(self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGE1-ETH1'],
                                  dst_ip=self.tb_params['TGB2-ETH1'],sp=self.sps[0],ports=['162']))
            nepk = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            out = getGmsRestSession(GmsRestURL.SNMP % (nepk,'false'))
            assert_true(out['trapsink']=={'sink': {(lab_credentials.get('ip_1906')): {'self': (lab_credentials.get('ip_1906')), 'community': 'public', 'enable': True, 'type': 'trap-v2c'}}},'trap config error')
            assert_true(out['v3']['users']['admin']['auth_key']=='0x332c8199f4d416e26da40727bd42e501e02da087','auth-key not found')

        except Exception:
            raise
        finally:
            pass

    def test23_ipsla(self):
        self.sps_name = ['ecvb1', 'ecvb2']
        #self.tgs_name = ['TGE1']
        self.init()
        self.step.genStep('verify https ipsla monitor after upgrade')
        out=self.allspsessions[0].execute("show ip-tracking ipsla-http-debug")
        assert_true("Final State                             : UP" in out,'state in not UP')
                    #"Final State                                         : UP"
        assert_true("www.goole.com" in out and "wan2" in out,"interface or url is not correct")
        self.step.genStep('verify vrrp ipsla monitor after upgrade and action when monitor is breached by reducing vrrp prio')
        try:
            self.allspsessions[0].execute("interface lan0 shutdown")
            time.sleep(90)
            vrrp = self.allspsessions[0].execute("show vrrp")
            assert_true("Current Priority          : 131" in vrrp,"current prio is not 131")
            self.allspsessions[0].execute("no interface lan0 shutdown")
            time.sleep(90)
            vrrp = self.allspsessions[0].execute("show vrrp")
            assert_true("Current Priority          : 132" in vrrp,"current prio is not 132")
            assert_true("Current State             : master" in vrrp,"state should be master")
        except Exception:
            raise
        finally:
            self.allspsessions[1].execute("no interface lan0 shutdown")

        self.step.genStep(
            'verify interface ipsla monitor after upgrade and action when monitor is breached by disabling tunnel')
        try:
            self.allspsessions[1].execute("interface wan0 shutdown")
            time.sleep(90)
            state = self.allspsessions[1].execute("show interfaces tunnel Passthrough_wan2 summary")
            assert_true("Up - IP SLA Disabled" in state)
            self.allspsessions[1].execute("no interface wan0 shutdown")
            time.sleep(90)
            state = self.allspsessions[1].execute("show interfaces tunnel Passthrough_wan2 summary")
            assert_true("Up - Active" in state)
        except Exception:
            raise
        finally:
            self.allspsessions[0].execute("no interface wan0 shutdown")
        self.step.genStep('verify all overlay ipsla monitors are up')
        out=self.allspsessions[0].execute("show ip-tracking ipsla-if-debug")
        assert_true("Final State                             : DOWN" not in out,'state in not UP')


    def test24_ssl_optimization(self):
        """
        copied the cert to appliances, confiured optimization policies
        """
        self.sps_name = ['ecve1', 'ecvb2']
        self.tgs_name = ['TGE1','TGB3']
        self.init()
        self.step.genStep('SSL Optimization')
        try:
            self.tgs[0]['tgsess'].execute("killall openssl")
            self.tgs[1]['tgsess'].execute("killall openssl")
            self.tgs[0]['tgsess'].execute('openssl s_server -cert csr.pem -key key.pem -accept 443 -cipher ECDHE-RSA-AES256-GCM-SHA384 -msg',timeout=10)
            self.tgs[1]['tgsess'].execute(
                ('openssl s_client -connect ' + lab_credentials.get('ip_2005') + ':443 -msg -CAfile csr.pem -tls1_2'),timeout=10)
            time.sleep(20)
            expected_flow_details = [
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'TCP Acceleration Status',
                 'value': 'Yes'
                 },
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'SSL Acceleration Configured',
                 'value': 'Yes'
                 },
                {'section': 'Optimization',
                 'sub_section': 'Optimization',
                 'flow_field': 'SSL Acceleration Status',
                 'value': 'Yes'
                 }
            ]

            # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'], port="443",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute("killall openssl")
            self.tgs[1]['tgsess'].execute("killall openssl")

    def test27_avc_verification(self):
        """
        copied the cert to appliances, confiured optimization policies
        """
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("avc verfiy sftp as ssh appliaction in flow page")
        try:
            self.tgs[0]['tgsess'].execute("sftp %s" % self.tb_params['TGB3-ETH1'])
            time.sleep(10)
            expected_flow_details = [
                        {'section': 'AVC/DNS',
                         'sub_section': 'Application',
                         'flow_field': 'Application',
                         'value': 'Ssh (port-protocol)'
                         }
                    ]

                    # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'], port="22",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute('killall sftp')
        time.sleep(30)
        try:
            self.step.genInfo("avc verfiy DNS by sending curl cmd")
            self.tgs[0]['tgsess'].execute("curl www.google.com")
            time.sleep(30)
            expected_flow_details = [
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': 'Dns (dpi)'
                 }
            ]

            # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="53",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute('killall curl')
        time.sleep(30)

        self.step.genInfo("avc verfiy SNMP by sending snmp trap")
        self.tgs[0]['tgsess'].execute(("snmptrap -v 2c -c public " + lab_credentials.get('ip_1995') + " '' SNMPv2-MIB::coldStart SNMPv2-MIB::sysName.0 s 'MyDevice'"))
        time.sleep(30)
        expected_flow_details = [
            {'section': 'AVC/DNS',
             'sub_section': 'Application',
             'flow_field': 'Application',
             'value': 'Snmp (dpi)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB2-ETH1'], port="162",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

    def test28_tunnel_setting(self):
        """
        copied the cert to appliances, confiured optimization policies
        """
        self.sps_name = ['ecva1','ecva2']
        #self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("verify IPSEC Tunnel is up")
        state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvc1_IPSECTest1-IPSECTest1 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state,'IPSEC tunnel is not up')
        self.step.genInfo("verify GRE Tunnel is up")
        state = self.allspsessions[1].execute("show interfaces tunnel to_eupval-ecve1_GRETest2-GRETest2 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state, 'GRE tunnel is not up')

    def test29_ipsec_key_rotation(self):
        """
        IPSEC key rotation. modify the setting to rotate the key in next 3 minutes and verify it in audit logs.
        """
        self.sps_name = ['ecva1']
        #self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("verify IPSEC key rotation")
        rotate_key = self.config_to_rotate_ipsec_key()
        postGmsRestSession(GmsRestURL.IKELESSCONFIG, rotate_key)
        time.sleep(240)
        self.step.genStep("verify key rotated usng logs")
        self.verify_key_rotation_in_audit_log()
        self.revert_key_rotation_changes()
        self.step.genInfo("verify IPSEC udp Tunnel is up")
        state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvb1_MPLS1-MPLS1 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state,'IPSEC tunnel is not up')

    def test30_qos_config_on_overlay(self):
        """
        IPSEC key rotation. modify the setting to rotate the key in next 3 minutes and verify it in audit logs.
        """
        self.sps_name = ['ecva1','ecva2']
        # self.tgs_name = ['TGE1']
        self.init()
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], src='TGA1',
                            dst='TGE1')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN DSCP Configured',
             'value': 'af11'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN DSCP Configured',
             'value': 'af12'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)
##############################
        self.sendallTraffic(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], src='TGA2',
                            dst='TGC1')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN DSCP Configured',
             'value': '62'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN DSCP Configured',
             'value': 'af21'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN TX DSCP',
             'value': '62 (ecn:0)'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN TX DSCP',
             'value': 'af21 (ecn:0)'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN RX DSCP',
             'value': 'af21 (ecn:0)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], port="0",
                                  sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)


    def test31_WAN_Bonding(self):
        """
        WAN Bonding (HA, HQ, HT and HE and Custom)
        """
        self.sps_name=['ecvd1']
        self.init()
        state = self.allspsessions[0].execute("show overlay default")
        assert_true("high-quality" in state,"exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay D1C2_RegHnS")
        assert_true("high-efficiency" in state, "exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay Test")
        assert_true("high-availability" in state, "exp bonding policy not found")

        state = self.allspsessions[0].execute("show overlay C2E1_HnS")
        assert_true("high-throughput" in state, "exp bonding policy not found")

    def test32_saas_optimization(self):

        """
        SaaS Optimization Adobe
        """
        self.sps_name = ['ecva2','ecvc1']
        self.tgs_name = ['TGA2']
        self.application='adobe.com'
        self.init()
        self.dst_ip = src_ip = self.tb_params['TGC1-ETH1']
        # self.tgs[0]['tgsess'].execute('curl https://adobe.com')
        self.sendsslTraffic(tg=self.tgs[0]['tgsess'], domain= self.application)
        time.sleep(5)
        expected_flow_details = [
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_domain=self.application, sp=self.sps[0], port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

        # expected_flow_details = [
        #     {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
        #      'value': 'Yes'},
        #     {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
        #      'value': 'Yes'}]
        # assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_domain=self.application, sp=self.sps[1], port=443,
        #                                   multiple_details=True, expected_flow_details=expected_flow_details,
        #                                   ended_flow=True, end_time='5m'))

    def tearDown(self):
        try:
         self.step.genInfo("Restore settings as part of Tear down process.")
        # self.removeBIO()
        # self.localtg1sess.close()
        except:
            pass
        finally:
            pass