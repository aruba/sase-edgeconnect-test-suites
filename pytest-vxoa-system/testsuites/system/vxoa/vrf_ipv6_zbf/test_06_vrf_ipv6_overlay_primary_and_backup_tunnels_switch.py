import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_06_vrf_ipv6_overlay_primary_and_backup_tunnels_switch
]
class Test06VrfIpv6OverlayPrimaryAndBackupTunnelsSwitch(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62777: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, verify the ipv6 traffic between sites with Primary/Backup tunnels.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP v6 traffic via ipv6 tunnel.
         
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_ipv6']
        self.tgs = self.drive_data['tgs']
        #self.app_lan_ips = self.drive_data['app_lan_ips']
        #self.config_dhcpv6_on_appliance_wan1()
        self.flow_count = 1
        self.flow_index = 0
        self.rest = GmsRest()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["7"], "backup": ["1"]},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]




    def test_06_vrf_ipv6_overlay_primary_and_backup_tunnels_switch(self):
        self.step.genInfo("Change")

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()

        self.step.genInfo("apply accept zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True,zones=[self.accept_zone], interfaces=["lan0"], 
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["lan0"], 
            vrfs=[self.red_segment])
        time.sleep(80)
        self.step.genInfo("send traffic and verfiy the intra zone traffic btw ecva/ecvb")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        time.sleep(30)
        #self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmpv6'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        self.step.genInfo("verfiy flow details %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.step.genInfo("shutdown the primary link and verify the flow")
        self.spsessions[0].execute("interface wan1 shutdown")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmpv6'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        self.step.genInfo("verfiy flow details %s" % expected_flow_details)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface wan1 shutdown")
            time.sleep(60)
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
