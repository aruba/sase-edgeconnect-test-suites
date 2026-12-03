import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import session


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44598
]
class Test_BGP_Bug_Fixed_44598(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-44940: Configured subnet should still be advertized to BGP peers after the appliance reboot
    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }
        self.usr_subnet = {
            (lab_credentials.get('ip_2448') + '/32'): [''],
            (lab_credentials.get('ip_2451') + '/32'): ['', (lab_credentials.get('ip_1273'))],
            # Routes configured with next-hop is the peer(VR) ip address will NOT be advertised to that peer(VR)
            (lab_credentials.get('ip_0143') + '/32'): [(lab_credentials.get('ip_1274'))]
        }
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def before(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        self.step.genStep("Remove exist bgp peers")
        self.spsessions[0].execute(('no bgp neighbor ' + lab_credentials.get('ip_1273')))
        self.spsessions[0].execute(('no bgp neighbor ' + lab_credentials.get('ip_1274')))

        self.step.genStep("Config some user subnet")
        beyond_8173 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
        subnet_export_to_vr12 = []
        for key in self.usr_subnet:
            sn = str(key)
            subnet_export_to_vr12.append(sn)
            for nh in self.usr_subnet[sn]:
                if nh == '':
                    self.step.genStep("config subnet %s without nexthop" % sn)
                    self.spsessions[0].execute('no subnet %s' % sn)
                    self.spsessions[0].execute('subnet %s' % sn)
                    self.spsessions[0].execute('subnet %s advertize enable' % sn)
                    self.spsessions[0].execute('subnet %s advertize-bgp enable' % sn)
                else:
                    self.step.genStep("config subnet %s with nexthop %s" % (sn, nh))
                    self.spsessions[0].execute('no subnet %s nexthop %s' % (sn, nh))
                    self.spsessions[0].execute('subnet %s nexthop %s' % (sn, nh))
                    self.spsessions[0].execute('subnet %s nexthop %s advertize enable' % (sn, nh))
                    if not beyond_8173:
                        self.spsessions[0].execute('subnet %s nexthop %s advertize-routing enable' % (sn, nh))
                    else:
                        self.spsessions[0].execute('subnet %s nexthop %s advertize-bgp enable' % (sn, nh))
                    self.spsessions[0].execute('subnet %s nexthop %s dir any' % (sn, nh))

    def verifyBGPBehavior(self):
        self.step.genStep("Verify configured subnets should be advertized to VR12 Before appliance reboot")
        subnet_export_to_vr12 = []
        for key in self.usr_subnet:
            sn = str(key)
            if self.usr_subnet[sn][0] != self.vr12_g2:
                subnet_export_to_vr12.append(sn)
        self.step.genInfo(subnet_export_to_vr12)
        vr12_subnet_before = getVRRoutes(self.vrs[0]['vr_sess'])
        self.step.genInfo(vr12_subnet_before)
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr12, vr12_subnet_before)
        assert_true(ret)

        self.__rebootAppliance()

        self.step.genStep("Wait bgp state to be established again")
        self.verifyBGPStatus()

        self.step.genStep("Verify configured subnets should still be advertized to VR12 After appliance reboot")
        vr12_subnet_after = getVRRoutes(self.vrs[0]['vr_sess'])
        ret2 = self.BGPCli.verifySubnetExported(subnet_export_to_vr12, vr12_subnet_after)
        assert_true(ret2)

    def __rebootAppliance(self, sp=0):
        self.spsessions[sp].execute('write memory', timeout=60)
        time.sleep(30)
        for num in range(1, 31):
            self.step.genStep("Retry the %d/30 times to reboot appliance in every 20 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genStep("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(20)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
                break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def after(self):
        self.step.genStep("Remove user configured subnet")
        for key in self.usr_subnet:
            sn = str(key)
            for nh in self.usr_subnet[sn]:
                if nh == '':
                    self.spsessions[0].execute('no subnet %s' % sn)
                else:
                    self.spsessions[0].execute('no subnet %s nexthop %s' % (sn, nh))

    def test_BGP_Bug_Fixed_44598(self):
        self.systemVxoaBGPPhaseTwoTemp()