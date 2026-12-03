import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_pe,
    pytest.mark.TestILRMPELocalPrefAffectRoutePolicies
]
class TestILRMPELocalPrefAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29694: ILRM 4 Port, BGP-PE, Route policies effected by local preference

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR7', 'sqabgp3-VR8']
        # TG
        self.tg_names = ['site3-tg1']
        # config VR4 as iBGP
        self.nbr_asn[4] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr3_g1, self.nbr_asn[3], 'enable', 0, self.bgp_pe, self.bgp_map[2], self.bgp_pwd, 'enable',
                     self.bgp_pref[3], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr4_g1, self.nbr_asn[4], 'enable', 0, self.bgp_pe, self.bgp_map[2], self.bgp_pwd, 'enable',
                     self.bgp_pref[4], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr8_g2, self.nbr_asn[8], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[1],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[1],
                'metric': self.vr_bgp_med[1],
                'neighbor': [
                    [self.ecva_wan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[1]
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            },
            '2': {
                'asn': self.nbr_asn[3],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[3],
                'metric': self.vr_bgp_med[3],
                'neighbor': [
                    [self.ecva_lan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[3]
            },
            '3': {
                'asn': self.nbr_asn[4],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[4],
                'metric': self.vr_bgp_med[4],
                'neighbor': [
                    [self.ecva_lan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[4]
            },
            '4': {
                'asn': self.nbr_asn[7],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[7],
                'metric': self.vr_bgp_med[7],
                'neighbor': [
                    [self.ecvc_wan0, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[7]
            },
            '5': {
                'asn': self.nbr_asn[8],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[8],
                'metric': self.vr_bgp_med[8],
                'neighbor': [
                    [self.ecvc_wan1, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[8]
            }
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c', self.ecva_wan0, self.ecvc_wan0, 0],
            ['c2a', self.ecvc_wan0, self.ecva_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

    def before(self):
        self.createTunnels()

    def verifyBGPAdvertise(self):
        self.step.genStep("Routes forwarded to peer should honor route export policies")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr4 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr4_g1)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr4_subnet = getVRRoutes(self.vrs[3]['vr_sess'], exp_route=(lab_credentials.get('ip_0140')))
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr4, vr4_subnet)
        assert_true(ret)

        self.step.genStep("Routes forwarded to bgp peer should be appended with local_pref metric")
        ret = verifySPAdvLocalPref(self.vrs[3]['vr_sess'], self.ecva_lan1, self.bgp_pref[4])
        assert_true(ret)

        self.step.genStep("Advertise Local preference from router to Ecorg appliance and check the behavior")
        # tshark verification
        self.tv = {
            # appliance mgmt
            'ip': self.sps[0]['mgmt_addr'],
            # specify a pcap tmp file
            'fn': '/var/tmp/bgp.pcap',
            # tcpdump on specify interface
            'if': 'lan1',
            # interact with peer
            'pr': self.vr4_g1,
            # local preference value
            'pf': self.bgp_pref[4],
            # local preference verify
            'vf': "LOCAL_PREF: %s" % self.bgp_pref[4]
        }

        self.step.genStep("[1/5] tcpdump to capture %s to %s" % (self.tv['if'], self.tv['fn']))
        # special switch from appliance cli to shell
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute('ll %s' % self.tv['fn'])
        self.spsessions[0].execute('rm -f %s' % self.tv['fn'])
        tcpdump_cmd = 'nohup tcpdump -i %s tcp -vvv -w %s -s 0 &' % (self.tv['if'], self.tv['fn'])
        self.spsessions[0].execute(tcpdump_cmd)
        # special switch from shell to appliance cli
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("[2/5] admin down and admin up the bgp peer to that specify interface")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.tv['pr'])
        time.sleep(5)
        self.spsessions[0].execute('bgp neighbor %s enable' % self.tv['pr'])
        time.sleep(5)

        self.step.genStep("[3/5] sleep 100 seconds for tcpdump to capture the new 'BGP UPDATE Message' message")
        time.sleep(100)
        # special switch from appliance cli to shell
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall tcpdump")
        # special switch from shell to appliance cli
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("[4/5] copy %s from sp to tg" % self.tv['fn'])
        self.tgs[0]['tgsess'].execute("ll %s" % self.tv['fn'])
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tv['fn'])
        sshpass_cmd = "sshpass -p admin scp admin@%s:%s %s" % (self.tv['ip'], self.tv['fn'], self.tv['fn'])
        self.step.genInfo(sshpass_cmd)
        ret = self.tgs[0]['tgsess'].execute(sshpass_cmd)
        self.step.genInfo(ret)
        res = self.tgs[0]['tgsess'].execute("ll %s" % self.tv['fn'])
        self.step.genInfo(res)

        self.step.genStep("[5/5] check and verify if vr bgp local_preference have been sent to sp or not with tshark")
        res = self.tgs[0]['tgsess'].execute("tshark -nr %s bgp" % self.tv['fn'])
        self.step.genInfo(res)
        ret = self.tgs[0]['tgsess'].execute('tshark -nr %s -R "bgp.local_pref==%s"' % (self.tv['fn'], self.tv['pf']))
        self.step.genInfo(ret)
        rows = ret.split('\r\n')
        # check if the last line is: Running as user "root" and group "root". This could be dangerous.
        if rows[-1].strip()[:1].isdigit():
            frame_number = int(rows[-1].strip().split()[0])
        else:
            frame_number = int(rows[-2].strip().split()[0])
        for i, row in enumerate(rows):
            if 'BGP UPDATE Message' in row:
                frame_number = int(row.strip().split()[0])
                self.step.genInfo("Found 'BGP UPDATE Message' row(%s): %s" % (frame_number, row.strip()))
                break
        res = self.tgs[0]['tgsess'].execute('tshark -nr %s -V frame.number==%s' % (self.tv['fn'], frame_number))
        assert_true(self.tv['vf'] in res)

        local_pref_is_ignored = "\r\n\
                    Inbound local_pref to Ecorg is ignored.\r\n\
                    Advertise local_pref from bgp peer to Ecorg,\r\n\
                    in packet capture we will see it being sent to Ecorg,\r\n\
                    and we do not see any metric change in Ecorg subnet table.\r\n\
                "
        self.step.genInfo(local_pref_is_ignored)

    def test_ILRMPELocalPrefAffectRoutePolicies(self):
        self.systemVxoaBGPPhaseTwoTemp()