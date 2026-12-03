import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.TestILRMBranchVerifyRoutesExportWithRedistributeLearnedBGPRoutesToSPPeersUnchecked
]
class TestILRMBranchVerifyRoutesExportWithRedistributeLearnedBGPRoutesToSPPeersUnchecked(TestCase):
    """
    vxoa-4148:ILRM - Branch - Verify routes export with Redistribute learned BGP routes to SP peers unchecked.

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV','Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR3-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.sp_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.vr_ip = self.tb_params['VR3-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.sp_wan0
        self.bgp_redistribute = 'disable'
        self.bgp_config = [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        # BGP Peers
        self.nbr_ip = self.vr_ip
        self.nbr_asn = 103
        self.nbr_import = 'enable'
        self.nbr_metric = 0
        self.nbr_type = 'Branch'
        # nbr export map refer to bug 32700
        self.nbr_export = 4294967295
        self.nbr_pwd = genRandomChar("alphabet", 8)
        self.bgp_nbr = [
            [self.nbr_ip, self.nbr_asn, self.nbr_import, self.nbr_metric, self.nbr_type, self.nbr_export, self.nbr_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [self.nbr_asn, self.sp_lan0, self.bgp_asn, self.nbr_pwd, self.vr_bgp_redistribute]
        # Expected BGP Peer state
        self.expected_state = 'Established'

        # create tunnel between dc-ecv and site2-ecv
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.sp_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.sp_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num,sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                count1 = response.count("passThrough")
                act_count = count - count1
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if act_count == exp_count:
                    break
                time.sleep(10)
            assert_equal(act_count, exp_count)

    def test_ILRMBranchVerifyRoutesExportWithRedistributeLearnedBGPRoutesToSPPeersUnchecked(self):
        self.__configTunnels()

        self.step.genStep("Configure BGP on %s" % self.vrs_name[0])
        configVRBGP(self.vrs[0]['vr_sess'], self.bgp_on_vr)

        self.step.genStep("Configure BGP peer on %s" % self.sp_name[0])
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config, self.bgp_nbr)

        self.step.genStep("Verify BGP Peer [%s] State should be [%s]" % (self.nbr_ip, self.expected_state))
        self.BGPCli.verifyBGPPeerState(self.spsessions[0], self.nbr_ip, self.expected_state)

        self.step.genStep("Get local Appliance BGP learned subnet")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        
        local_subnet_bgp = self.BGPCli.getImportSubnet(self.spsessions[0], self.nbr_ip)

        self.step.genStep("Get remote Appliance learned subnet")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        
        remote_subnet_learned = self.BGPCli.getSubnet(self.spsessions[1], 'learned')

        self.step.genStep("Verify appliance doesn't advertise BGP learned subnets to SP peers via subnet sharing")
        for subnet in local_subnet_bgp:
            assert_true(subnet not in remote_subnet_learned)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)