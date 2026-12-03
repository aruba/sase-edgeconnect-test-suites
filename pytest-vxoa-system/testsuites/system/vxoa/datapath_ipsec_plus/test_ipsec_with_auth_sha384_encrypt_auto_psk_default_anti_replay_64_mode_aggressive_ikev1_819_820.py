import pytest
import lab_credentials
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.test_ipsec_with_auth_sha384_encrypt_auto_psk_default_anti_replay_64_mode_aggressive_ikev1_819_820,
    pytest.mark.skip()
]
class TestIPSecWithAuthSHA384EnCryptAutoPSKDefaultAntiReplay64ModeAggressiveIKEV1819And820(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-49553:IPSEC Tunnel with Auth SHA384,Encrypt Auto,PSK Default,Anti-replay 64,Exchange Mode Aggressive,
    One appliance with 8.1.9, another with <redacted-ip>
    author: Roxanne
    """
    def init(self):
        self.case_num = 30
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.test_version1 = '8.1.9'
        self.test_version2 = '8.2.0'
        self.tb = GmsTestGlobals.getTestbed().name

    def test_ipsec_with_auth_sha384_encrypt_auto_psk_default_anti_replay_64_mode_aggressive_ikev1_819_820(self):
        self.systemVxoaIPsecIKEV1Temp()

    def __configIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(10)
        self.step.genStep("Configure IPSec and IKE Attributes.")
        # pre-convert data
        # in ui, choose auto, in rest api, post ''
        if self.ipsec_ealg == "auto":
            self.ipsec_ealg = ""

        # in ui, choose auto, in rest api, post default
        if self.ike_ealg == "auto":
            self.ike_ealg = "default"

        if self.pfsgroup == "disable":
            self.pfs = False
            self.pfsgroup = "14"
        else:
            self.pfs = True

        if self.ike_preshared_key == "default":
            self.ike_preshared_key = lab_credentials.get('ipsec_psk')

        # appliance A: 8.1.7
        tunnel = {
            self.tunnel_name[0]:
                {
                    "alias": self.tunnel_name[0],
                    "mode": self.mode,
                    "source": self.local_ip[0],
                    "destination": self.remote_ip[0],
                    "admin": "up",
                    "pkt": {
                        "fec_enable_str": "disable",
                        "reorder_wait": 100,
                        "fec_reset_intvl": 10,
                        "fec_max_ratio": 10,
                        "fec_min_ratio": 0
                    },
                    "threshold": {
                        "retry_count": 30,
                        "fastfail": 0,
                        "latency": 0,
                        "loss": 0,
                        "jitter": 0,
                        "fastfail-wait-base": 150,
                        "fastfail-wait-rtt": 2
                    },
                    "ctrl_pkt": {
                        "dscp": "be"
                    },
                    "auto_mtu": True,
                    "mtu": "1496",
                    "max_bw_auto": True,
                    "min_bw": 32,
                    "udp_dest_port": 4163,
                    "udp_flows": 256,
                    "ipsec_enable": True,
                    "ipsec":
                        {
                            "security":
                                {
                                    "ah": {"algorithm": self.ipsec_aalg},
                                    "esp": {"algorithm": self.ipsec_ealg}
                                },
                            "lifetime": int(self.lifetime),
                            "lifebytes": int(self.lifebytes),
                            "pfs": self.pfs,
                            "pfsgroup": self.pfsgroup,
                            "ike_aalg": self.ike_aalg,
                            "ike_ealg": self.ike_ealg,
                            "dhgroup": self.dhgroup,
                            "ike_lifetime": int(self.ike_lifetime),
                            "dpd_delay": int(self.dpd_delay),
                            "dpd_retry": int(self.dpd_retry),
                            "id_type": self.id_type,
                            "id_str": self.id_str,
                            "exchange_mode": self.exchange_mode
                        },
                    "ipsec_arc_window": self.anti_replay,
                    "presharedkey": self.ike_preshared_key
                }
            }
        self.step.genInfo(tunnel)
        appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, tunnel, self.sps[0])

        tunnel = {
            self.tunnel_name[1]:
                {
                    "alias": self.tunnel_name[1],
                    "mode": self.mode,
                    "source": self.local_ip[1],
                    "destination": self.remote_ip[1],
                    "admin": "up",
                    "pkt": {
                        "fec_enable_str": "disable",
                        "reorder_wait": 100,
                        "fec_reset_intvl": 10,
                        "fec_max_ratio": 10,
                        "fec_min_ratio": 0
                    },
                    "threshold": {
                        "retry_count": 30,
                        "fastfail": 0,
                        "latency": 0,
                        "loss": 0,
                        "jitter": 0,
                        "fastfail-wait-base": 150,
                        "fastfail-wait-rtt": 2
                    },
                    "ctrl_pkt": {
                        "dscp": "be"
                    },
                    "auto_mtu": True,
                    "mtu": "1496",
                    "max_bw_auto": True,
                    "min_bw": 32,
                    "udp_dest_port": 4163,
                    "udp_flows": 256,
                    "ipsec_enable": True,
                    "ipsec":
                        {
                            "security":
                                {
                                    "ah": {"algorithm": self.ipsec_aalg},
                                    "esp": {"algorithm": self.ipsec_ealg}
                                },
                            "lifetime": int(self.lifetime),
                            "lifebytes": int(self.lifebytes),
                            "pfs": self.pfs,
                            "pfsgroup": self.pfsgroup,
                            "ike_aalg": self.ike_aalg,
                            "ike_ealg": self.ike_ealg,
                            "dhgroup": self.dhgroup,
                            "ike_lifetime": int(self.ike_lifetime),
                            "dpd_delay": int(self.dpd_delay),
                            "dpd_retry": int(self.dpd_retry),
                            "id_type": self.id_type,
                            "id_str": self.id_str,
                            "exchange_mode": self.exchange_mode,
                            "ike_version": int(self.ike_version)
                        },
                    "ipsec_arc_window": self.anti_replay,
                    "presharedkey": self.ike_preshared_key}
        }
        self.step.genInfo(tunnel)
        appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, tunnel, self.sps[1])

        self.step.genInfo('Wait for 60 seconds.')
        time.sleep(60)

    def tearDown(self):
        try:
            self.step.genStep("Abort the traffics generated by iperf")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            self.upgradeToSpecifiedVersion(self.orig_version)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

