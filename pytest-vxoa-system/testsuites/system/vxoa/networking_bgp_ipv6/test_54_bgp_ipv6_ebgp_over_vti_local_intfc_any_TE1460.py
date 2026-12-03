import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_54_bgp_ipv6_ebgp_over_vti_local_intfc_any_TE1460
]
class Test10BgpIPv6EBgpOverVTILocalIntfcAny(SystemVxoaBgpIPv6, TestCase):
    """
    TE-1460: IPv6 third-party tunnel , BGP over VTI automation
    Bringup IPv6 BGP (EBGP) session with local interface configured "any"

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6 IPSEC Tunnel VTI
    author: Daneswari.

    steps:
    1. Define BGP session parameters such as ASN, peer IP, and timers.
    2. Establish a BGP session between ECVB and VR5 using IPv6.
    3. Add an internal IPv6 subnet to the configuration.
    4. Set up an IPv6 IPSEC tunnel on SP and VR with specific key and tunnel names.
    5. Ensure the IPSEC tunnel is UP.
    6. Configure Virtual Tunnel Interface (VTI) on SP with IPv6 addresses.
    7. Validate the VTI configuration on SP.
    8. Ping VTI Interface, test connectivity by pinging the SP VTI interface from the VR VTI interface.
    9. Disable BGP, remove configurations, and clean up sessions.
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.sp_asn = 500
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'any'
        self.peer_asn = 600
        self.peer_keep_alive_timer = 60
        self.peer_hold_timer = 180
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.subnet_to_add = self.drive_data['ecvb_lan2_ipv6_network'][0]
        "ecvb_lan2_ipv6_network"
        self.vr_asn = 600
        self.vr_remote_as = 500
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts

    def test_54_bgp_ipv6_ebgp_over_vti_local_intfc_any_TE1460(self):
        self.systemVxoaBgpIPv6() #bgo session between ECb and VR5 on ipv6 ip.
        self.add_internal_subnet("ipv6", self.subnet_to_add) #"<redacted-ip>/64"
        self.configIPv6IPSECtunnelOnSP(self.sp,self.vr_bgp_neighbor,self.peer_ip,key="ecorg")
        self.configIPv6IPSECtunnelOnVR(self.bgp_vr, self.peer_ip,self.vr_bgp_neighbor, vti_ip=(lab_credentials.get('ip6_0796')), key="ecorg",
                                  tunnel_name='Tunnel100')
        self.verifyIpv6IpsecTunnelUp(self.ecvb_session)
        self.configIPv6VTIOnSP(self.sp, "vti1", (lab_credentials.get('ip6_0795')))
        self.verifyipv6VTIOnSP(self.ecvb_session, "vti1", (lab_credentials.get('ip6_0795')))
        assert_true(self.ping_SP_vti_iface(self.bgp_vr,(lab_credentials.get('ip6_0795'))),"Unable to ping SP VTI interface from VR VTI iface")

    def tearDown(self):
        try:
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.deleteIPv6VTIOnSP(self.sp, "vti1")
            self.deleteIPv6IPSECtunnelOnSP(self.sp)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
