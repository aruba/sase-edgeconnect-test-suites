import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_TE_1121_eBGP_ecmp_post_reboot,
    pytest.mark.bgp_ecmp
]


class test_TE_1121_eBGP_ecmp_post_reboot(SystemVxoaBGPCFD, TestCase):
    '''
    TE-1121
    Testbed: SQA_Auto_VRF4

    Steps:
    # Configure eBGP on appliance autovrf-cva using lan1 and lan2
    # Configure eBGP peering on VR1(G1) and VR9(G1)
    # Advertise same prefix from VR1 and VR9 and confirm ECMP route on appliance
    # Disable BGP, reboot appliance, re-enable BGP and confirm ECMP still has both paths

    author: copilot
    '''

    def init(self):
        self.sp_ix = 0
        self.vr_names = ['VR1', 'VR9']
        self.tg_names = []
        self.appliance_bgp_cfg = {'asn': '304', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.vr_asn = 3044
        self.repro_prefix = (lab_credentials.get('ip_0453'))
        self.repro_mask = ('255.255.255.255')
        self.repro_prefix_cidr = (lab_credentials.get('ip_0453') + '/32')
        self.peers = [
            {
                'name': 'VR1',
                'vr_ix': 0,
                'appliance_if_key': 'ecva-lan1',
                'vr_peer_ip_key': 'VR1-G1'
            },
            {
                'name': 'VR9',
                'vr_ix': 1,
                'appliance_if_key': 'ecva-lan2',
                'vr_peer_ip_key': 'VR9-G1'
            }
        ]

    def _validate_required_testbed_params(self):
        self.step.genStep('Validate testbed parameter keys for TE-1121')
        for peer in self.peers:
            assert_true(peer['appliance_if_key'] in self.tb_params,
                        '{} is missing in testbed parameters'.format(peer['appliance_if_key']))
            assert_true(peer['vr_peer_ip_key'] in self.tb_params,
                        '{} is missing in testbed parameters'.format(peer['vr_peer_ip_key']))

    def _configure_vr_peer(self, peer):
        vr_bgp_cfg = [
            'ip route {} {} Null0'.format(self.repro_prefix, self.repro_mask),
            'router bgp {}'.format(self.vr_asn),
            'bgp log-neighbor-changes',
            'redistribute connected',
            'redistribute static',
            'neighbor {} remote-as {}'.format(self.tb_params[peer['appliance_if_key']], self.appliance_bgp_cfg['asn']),
            'end'
        ]
        self.ConfigVR(vr_bgp_cfg, VR=self.vrs[peer['vr_ix']])
        self.show_vr_config(self.vrs[peer['vr_ix']])

    def _cleanup_vr_peer(self, peer):
        self.ConfigVR(['no ip route {} {}'.format(self.repro_prefix, self.repro_mask), 'end'],
                      VR=self.vrs[peer['vr_ix']])
        self.clear_bgp(VR=self.vrs[peer['vr_ix']])

    def _validate_ecmp(self, ecmp='Yes'):
        self.step.genStep('Verify appliance BGP route table ECMP={} for {}'.format(ecmp, self.repro_prefix_cidr))
        assert_true(self.verify_bgp_route_table(
            self.spsessions[self.sp_ix],
            self.repro_prefix_cidr,
            **{'ECMP': ecmp, 'Next_Hop_Addr': self.tb_params[self.peers[0]['vr_peer_ip_key']]}
        ))
        assert_true(self.verify_bgp_route_table(
            self.spsessions[self.sp_ix],
            self.repro_prefix_cidr,
            **{'ECMP': ecmp, 'Next_Hop_Addr': self.tb_params[self.peers[1]['vr_peer_ip_key']]}
        ))

    def _recreate_appliance_sessions(self):
        self.step.genStep('Recreate appliance CLI sessions after reboot')
        for sess in getattr(self, 'spsessions', []):
            try:
                sess.close()
            except Exception:
                pass
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if hasattr(self, 'BGPCli'):
            self.BGPCli = self.BGPCli.__class__(self.sps, self.spsessions)

    def _wait_for_cli_reconnect(self, sp_ix=0, retry=40, wait=15):
        self.step.genStep('Wait for appliance CLI reconnect after reboot')
        for _ in range(retry):
            try:
                sess = ApplianceSession(self.sps[sp_ix])
                sess.execute('show version concise', timeout=60)
                try:
                    self.spsessions[sp_ix].close()
                except Exception:
                    pass
                self.spsessions[sp_ix] = sess
                if hasattr(self, 'BGPCli'):
                    self.BGPCli = self.BGPCli.__class__(self.sps, self.spsessions)
                return True
            except Exception:
                time.sleep(wait)
        return False

    def before(self):
        self.step.genStep('TE-1121 setup: clear existing BGP/ECMP configuration')
        self._validate_required_testbed_params()
        tgs = getattr(self, 'tgs', [])
        tgs[0]['tgsess'].execute('killall ping') if len(tgs) > 0 else None
        self._cleanup_vr_peer(self.peers[0])
        self._cleanup_vr_peer(self.peers[1])
        self.ConfigEcmp(self.sps[self.sp_ix], 'false')
        self.DisableBGP(self.sps[self.sp_ix])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix], '')

    def test_TE_1121_eBGP_ecmp_post_reboot(self):
        self.step.genStep('Configure BGP on appliance autovrf-cva (AS {})'.format(self.appliance_bgp_cfg['asn']))
        self.configbgp(self.sps[self.sp_ix], **self.appliance_bgp_cfg)
        self.step.genStep('Enable ECMP on appliance')
        self.ConfigEcmp(self.sps[self.sp_ix])

        for peer in self.peers:
            self.step.genStep('Configure appliance neighbor for {}'.format(peer['name']))
            self.ConfigBGPNeighbour(
                self.sps[self.sp_ix],
                **{'remote_as': self.vr_asn, 'n_ip': self.tb_params[peer['vr_peer_ip_key']]}
            )

            self.step.genStep('Configure BGP/static route on {}'.format(peer['name']))
            self._configure_vr_peer(peer)

            self.step.genStep('Validate BGP peering with {}'.format(peer['name']))
            assert_true(
                self.ValidateBGPStatus(
                    self.tb_params[peer['vr_peer_ip_key']],
                    appliance=self.spsessions[self.sp_ix],
                    retry=20
                ),
                'BGP peering failed with {}'.format(peer['name'])
            )

        self.step.genStep('Baseline validation: ECMP has both next-hops before trigger')
        self._validate_ecmp('Yes')

        self.step.genStep('Trigger: disable appliance BGP')
        self.DisableBGP(self.sps[self.sp_ix])
        time.sleep(10)

        self.step.genStep('Trigger: reboot appliance autovrf-cva')
        self.spsessions[self.sp_ix].execute('end')
        self.spsessions[self.sp_ix].execute('reboot')
        reboot_wait_ok = session.waitForAppliancesToReboot([self.spsessions[self.sp_ix]], unreachableTimeout=300)
        if not reboot_wait_ok:
            self.step.genWarning('Ping-based reboot wait missed unreachable window; continuing with CLI reconnect polling')
        assert_true(self._wait_for_cli_reconnect(self.sp_ix), 'Failed to reconnect appliance CLI after reboot')

        self.step.genStep('Post-reboot: re-enable BGP and verify both peers establish')
        self.configbgp(self.sps[self.sp_ix], **self.appliance_bgp_cfg)
        time.sleep(60)
        for peer in self.peers:
            assert_true(
                self.ValidateBGPStatus(
                    self.tb_params[peer['vr_peer_ip_key']],
                    appliance=self.spsessions[self.sp_ix],
                    retry=30
                ),
                'BGP peering did not recover with {}'.format(peer['name'])
            )

        self.step.genStep('Post-trigger validation: ECMP route still has both next-hops')
        self._validate_ecmp('Yes')

    def after(self):
        try:
            self.step.genStep('TE-1121 teardown: clear ECMP/BGP/static route configuration')
            tgs = getattr(self, 'tgs', [])
            tgs[0]['tgsess'].execute('killall ping') if len(tgs) > 0 else None
            self._cleanup_vr_peer(self.peers[0])
            self._cleanup_vr_peer(self.peers[1])
            self.ConfigEcmp(self.sps[self.sp_ix], 'false')
            self.DisableBGP(self.sps[self.sp_ix])
            self.DeleteBGPNeighbor(self.sps[self.sp_ix], '')
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
