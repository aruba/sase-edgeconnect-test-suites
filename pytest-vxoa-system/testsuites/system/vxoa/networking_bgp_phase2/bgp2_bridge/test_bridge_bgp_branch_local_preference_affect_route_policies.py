import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp_phase2_mini,
    pytest.mark.bgp2_bridge_branch,
    pytest.mark.TestBridgeBranchLocalPrefAffectRoutePolicies
]
class TestBridgeBranchLocalPrefAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29720: Bridge 4 Port, BGP-Branch, Route policies effected by local preference

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # TG
        self.tg_names = ['site5-tg2']
        # config VR13 as iBGP
        self.nbr_asn[13] = self.bgp_asn[5]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], 0, self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], 0, self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[5]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[12],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[12],
                'metric': self.vr_bgp_med[12],
                'neighbor': [
                    [self.ecvf_bvi0, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[12]
            },
            '1': {
                'asn': self.nbr_asn[13],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[13],
                'metric': self.vr_bgp_med[13],
                'neighbor': [
                    [self.ecvf_bvi1, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[13]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Routes forwarded to peer should honor route export policies")
        subnet_export_to_vr12 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr12_g2)
        vr12_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr12, vr12_subnet)
        assert_true(ret)

        self.step.genStep("Routes forwarded to bgp peer should be appended with local_pref metric")
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvf_bvi0, self.bgp_pref[1])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_pref[2])
        assert_true(ret_2)

        self.step.genStep("Advertise Local preference from router to ecorg appliance and check the behavior")
        # tshark verification
        self.beyond_82 = compareApplianceVersion(self.spsessions[0], '8.2')
        self.tv = {
            'ip': self.sps[0]['mgmt_addr'],
            'fn': '/var/tmp/bgp.pcap',
            'if': 'wan1' if self.beyond_82 else 'bvi1',
            'pr': self.vr13_g2,
            'pf': self.bgp_pref[2],
            'vf': "LOCAL_PREF: %s" % self.bgp_pref[2]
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

    def test_BridgeBranchLocalPrefAffectRoutePolicies(self):
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        ssh_cmds = [
            "ssh server host-key-algos ssh-rsa ecdsa-sha2-nistp256-cert-v01@openssh.com ecdsa-sha2-nistp384-cert-v01@openssh.com ecdsa-sha2-nistp521-cert-v01@openssh.com ssh-ed25519-cert-v01@openssh.com rsa-sha2-512-cert-v01@openssh.com rsa-sha2-256-cert-v01@openssh.com ecdsa-sha2-nistp256 ecdsa-sha2-nistp384 ecdsa-sha2-nistp521 ssh-ed25519 rsa-sha2-512 rsa-sha2-256",
            "ssh server mac-algos hmac-sha1-96 hmac-sha1 hmac-sha2-256 hmac-sha2-512"]
        if self.beyond9420:
            for cmd in ssh_cmds:
                try:
                    self.spsessions[0].execute(cmd)
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                    self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.systemVxoaBGPPhaseTwoTemp()