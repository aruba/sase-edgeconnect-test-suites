import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.configurationcli import *
from conftest import assert_true

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_edge_ha,
    pytest.mark.test_000_interface_as_tunnel_source_edge_ha_setup
]

class test_000_interface_as_tunnel_source_edge_ha_setup(InterfaceAsTunnelSourceTemp, TestCase):
    """
    Setup File for Edge HA testcases under ESW-921: Interface as Tunnel Source and DORA Process Restart

    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart

    author: nikhitha

    steps:
    1. Configure DHCP Services on WANEM for DHCPv4 and DHCPv6
    2. Enable Restart DHCP on the Appliances
    3. Change wan0 label to MPLS1 on Appliance A
    4. Change wan0 label to MPLS2 on Appliance B
    5. Change wan0 label to MPLS1 and wan2 label to MPLS2 on Appliance C
    6. Configure HA between Appliance A and Appliance B
    7. Create and Apply BIO
    8. Configure VRRP on LAN Interfaces
    9. Configure VRRP convergence routes on source and destination TGs
    10. Wait for tunnels to come up
    11. Close all appliances, WANEM and TG sessions in tearDown
    """
    def init(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.sp_nepk = [a_ne, b_ne]
        self.vrrp_rest_type = 'vxoa'

        self.src_tg = 'TGA1'
        self.dst_tg = 'TGC2'
        self.tgs_name = [self.src_tg, self.dst_tg]

        self.master_prirority = self.drive_data['priority'][0]
        self.backup_prirority = self.drive_data['priority'][1]
        self.ha_link = 'lan1'

        self.ha_localIP = self.drive_data['ha_localIP'][0]
        self.ha_peerIP = self.drive_data['ha_peerIP'][0]
        self.haSyncInterface = self.drive_data['haSyncInterface'][0]
        self.ha_subnet = self.drive_data['ha_subnet'][0]
        self.ha_mask = self.drive_data['ha_mask'][0]
        self.ha_vlanStart = self.drive_data['ha_vlanStart'][0]
        self.ecva_expected_state = self.drive_data['vrrp_states'][0]
        self.ecva_expected_state_new = self.drive_data['vrrp_states'][1]
        self.ecvb_expected_state = self.drive_data['vrrp_states'][1]
        self.ecvb_expected_state_new = self.drive_data['vrrp_states'][0]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))


    def test_000_interface_as_tunnel_source_edge_ha_setup(self):

        self.del_interface(spa = self.sps[0], iface = 'wan1')

        self.step.genStep("Configure DHCP Services on WANEM for DHCPv4 and DHCPv6")
        self.configWanemDhcpdServices(intf_mode='dhcpv4')
        self.configWanemDhcpdServices(intf_mode='dhcpv6')

        self.step.genStep("Enable Restart DHCP on the Appliances")
        self.enableDisableRestartDhcp(sp=self.sps[0], enable=True)
        self.enableDisableRestartDhcp(sp=self.sps[1], enable=True)

        self.step.genStep("Appliance A: Change wan0 label to MPLS1")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0"], labels=["MPLS1"], fwmodes='Allow All')

        self.step.genStep("Appliance B: Change wan0 label to MPLS2")
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0"], labels=["MPLS2"], fwmodes='Allow All')

        self.step.genStep("Appliance C: Change wan0 label to MPLS1 and wan2 label to MPLS2")
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, interfaces=["wan0", "wan2"], labels=["MPLS1", "MPLS2"], fwmodes='Allow All')

        self.update_deployment_profile(sp=self.sps[0], all_update=False, nexthop_update=True, interfaces=["lan0"],
                                       next_hops=[self.tb_params['VRRP_AB-IP']])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, nexthop_update=True, interfaces=["lan0"],
                                       next_hops=[self.tb_params['VRRP_AB-IP']])

        self.step.genStep("Configure HA between Appliance A and Appliance B")
        self.configHA()

        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441'))):
            json_data = '''["%s","%s"]''' % (self.sp_nepk[0], self.sp_nepk[1])
            json_data = json.loads(json_data)
            postGmsRestSession(GmsRestURL.CLUSTER_INIT_EDGEHA, json_data)

        self.step.genStep("Configure VRRP on LAN Interfaces")
        self.vrrp_rest_type = 'gms'

        self.step.genInfo("Removing any existing  VRRP configuration on both appliances")
        for sp in range(2):
            res = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], [])
            self.step.genInfo(res)
        time.sleep(10)

        self.configVRRPByRest(sp=0, vipaddr=self.tb_params['VRRP_AB-IP'] + '/24', priority=int(self.master_prirority))
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] + '/24', priority=int(self.backup_prirority))
        self.verifyVRRPConfigByRest(sp=0, vipaddr=self.tb_params['VRRP_AB-IP'] + '/24', priority=int(self.master_prirority))
        self.verifyVRRPConfigByRest(sp=1, vipaddr=self.tb_params['VRRP_AB-IP'] + '/24', priority=int(self.backup_prirority))
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(70)
        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB')
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                    'ECVB is not selected as Backup even having less priority than ECVA')


        self.step.genStep("Configure VRRP convergence routes on source and destination TGs")
        for tg in self.tgs:
            if tg['name'].endswith('TGA1'):
                ip1 = self.tb_params['VRRP_AB-IP']
                subnet1 = ".".join(self.tb_params[self.dst_tg + '-ETH1'].split(".")[:3])
                cmd_list = [f"ip route add 0.0.0.0/0 via {ip1}",
                            f"ip route add {subnet1}.0/24 via {ip1} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")

            elif tg['name'].endswith(self.dst_tg):
                ip2 = self.tb_params['ECVC-LAN2']
                subnet2 = ".".join(self.tb_params[self.src_tg + '-ETH1'].split(".")[:3])
                cmd_list = [f"ip route add 0.0.0.0/0 via {ip2}",
                            f"ip route add {subnet2}.0/24 via {ip2} dev eth1"]
                for cmd in cmd_list:
                    result = tg['tgsess'].execute(cmd)
                    self.step.genInfo(f"{cmd} : {result}")

        self.step.genStep("Create and Apply BIO")
        overlay_acl = "{\"data\":{\"Overlay_newoverlay\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_data = {"name": "newoverlay", "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"overlayAcl": overlay_acl},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels['MPLS1']], "secondary": [self.wan_labels['MPLS2']],
                                     "backup": []},
                        "bondingPolicy": "2",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}

        self.createBIO(BIOdetail=overlay_data)
        self.applyBIO(BIO='newoverlay')

        self.step.genStep("Wait for tunnels to come up")
        time.sleep(200)
    def tearDown(self):
        try:
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
            self.step.genStep('Close wanem session.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep("Clear all TG Infos")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)