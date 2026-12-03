import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_preferred_policy_order_with_different_vendors
]
class Test3rdPartyIpsecPreferredPolicyOrderWithDifferentVendors(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42536: In overlay for Internet traffic; set preferred policy order to Palo Alto, Symantec, zScaler and breakout locally using MPLS Passthru tunnel.  Now run Internet traffic, it should go over PA tunnel.
    VXOA-42537: In overlay for Internet traffic; set preferred policy order to Palo Alto, Symantec, zScaler and breakout locally using MPLS Passthru tunnel.  Admin down PA tunnel; run Internet traffic; it should go over symantec tunnel.
    VXOA-42538: In overlay for Internet traffic; set preferred policy order to Palo Alto, Symantec, zScaler and breakout locally using MPLS Passthru tunnel.  Admin down PA & Symantec tunnels; run Internet traffic; it should go over zscaler tunnel.
    VXOA-42539: In overlay for Internet traffic; set preferred policy order to Palo Alto, Symantec, zScaler and breakout locally using MPLS Passthru tunnel.  Admin down PA, Symantec & Zscaler tunnels; run Internet traffic; it should break out locally PT on MPLS tunnel.

    Modification: Removed Palo Alto from the test as it is having license issue.
    author: yizhang
    """
    def init(self):
        self.ol = {"name":self.ol_name,
                   "match":{'interfaceLabel': '4'},
                   "wanPorts":{"primary":["2"],"backup":[],"multiCrossConnect":{}},
                   "internetPolicy":{"policyList":[self.service_id[2],self.service_id[3],self.service_id[4],"local_breakout"],"localBreakout":{"backup":[],"primary":['1']}}}
        self.tunnel_paloalto = 'paloalto_tunnel'
        self.tunnel_symantec = 'symantec_tunnel'
        self.tunnel_zscaler = 'zscaler_tunnel'

    def restore(self):
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
        self.pt_tunnel = [self.tunnel_paloalto, self.tunnel_symantec, self.tunnel_zscaler] # For deleting

    def adminDownTunnel(self, tunnel):
        self.step.genStep("Admin down tunnel %s." % tunnel)
        self.spsessions[0].execute("interface tunnel %s admin down" % tunnel)
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def test_3rdpartyipsec_preferred_policy_order_with_different_vendors(self):
        # Apply overlay with preferred policy order:
        # paloalto, symantec, zscaler, breakout locally using MPLS pt tunnel
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()

        # Commenting paloalto as it has license issue, will uncomment when license is renewed
        """
        # Create Paloalto tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[1]  # 60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1]  # 50
        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][2]]
        self.pt_tunnel = [self.tunnel_paloalto]
        self.createPtTunnel()
        self.verifyTunnelUp()
        """

        # Create Symantec tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[2]  # aes256
        self.ike_dh = self.ike_dh_data[0]  #2
        self.ike_lifetime = self.ike_lifetime_data[0]  #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[1]  # aes256
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  #480
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  #0
        self.remote_ip = self.drive_data['symantec_remote_ip']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][3]]
        self.pt_tunnel = [self.tunnel_symantec]
        self.createPtTunnel()
        self.verifyTunnelUp()

        # Create Zscaler tunnel
        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[2]  # aes256
        self.ike_dh = self.ike_dh_data[0]  #2
        self.ike_lifetime = self.ike_lifetime_data[0]  #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.ipsec_pfs_enable = False
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  #480
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[0]  #0
        self.remote_ip = self.drive_data['zen']
        self.ike_identifier_remote = self.remote_ip
        self.service = [self.drive_data['service'][4]]
        self.pt_tunnel = [self.tunnel_zscaler]
        self.createPtTunnel()
        self.verifyTunnelUp()

        # Commenting paloalto as it has license issue, will uncomment when license is renewed
        #self.route_wan_routing = self.tunnel_paloalto
        #self.runFlowTest()

        #self.adminDownTunnel(self.tunnel_paloalto)
        self.route_wan_routing = self.tunnel_symantec
        self.runFlowTest()

        self.adminDownTunnel(self.tunnel_symantec)
        self.route_wan_routing = self.tunnel_zscaler
        self.runFlowTest()

        self.adminDownTunnel(self.tunnel_zscaler)
        self.route_wan_routing = "Passthrough_MPLS1_%s" % self.ol_name
        self.route_lan_routing = None
        self.runFlowTest()
