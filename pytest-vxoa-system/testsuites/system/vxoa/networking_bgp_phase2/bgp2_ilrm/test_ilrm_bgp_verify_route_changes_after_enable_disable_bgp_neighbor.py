import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.TestILRMVerifyRouteChangesAfterEnableDisableBGPNeighbor
]
class TestILRMVerifyRouteChangesAfterEnableDisableBGPNeighbor(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-43947: Test verify bgp learned routes withdraw and re-populate well after
                drop link to router and bring the link up again.
        1. Enable Subnet Sharing on both appliance ECVA and ECVC
        2. Create tunnel on appliance ECVA: a2c
        3. Create tunnel on appliance ECVC: c2a
        4. Established four different BGP type peers on local appliance ECVA:
            ECVA(AS:100) -- eBGP on wan0(BR) -- VR1(AS:101)
            ECVA(AS:100) -- eBGP on wan1(TR) -- VR2(AS:102)
            ECVA(AS:100) -- eBGP on lan0(PE) -- VR3(AS:103)
            ECVA(AS:100) -- iBGP on lan1(BR) -- VR4(AS:100)
        5. Established two different BGP type peers on remote appliance ECVC:
            ECVC(AS:300) -- eBGP on wan0(BR) -- VR7(AS:321)
            ECVC(AS:300) -- eBGP on wan1(TR) -- VR8(AS:322)
        6. Verify BGP learned/exported routes on ECVA and VR1/VR2/VR3/VR4 are as expected:
            1). BGP learned/exported routes on ECVA and VR1/VR2/VR3/VR4 are as expected;
        7. Admin Down eBGP Branch peer to VR2 or shutdown VR2 G2;
        8. Need to wait that BGP Peer become Admin Down/Idle first.
        9. Verify BGP learned/exported routes on ECVA and VR1/VR2/VR3/VR4 are as expected:
            1). After Admin Down VR2 routes should be withdrawn.
            2). BGP learned/exported routes on ECVA and VR1/VR3/VR4 are as expected;
        10. Admin Up eBGP Branch peer to VR2 or bring up VR2 G2;
        11. Need to wait that BGP Peer become Established again,
            and probable wait a few more time(>= keepalive seconds) for routes to be imported/exported.
        12. Verify BGP learned/exported routes on ECVA and VR1/VR2/VR3/VR4 are as expected:
            1). After Admin Up VR2 routes should be re-advertised.
            2). BGP learned/exported routes on ECVA and VR1/VR2/VR3/VR4 are as expected;
    author: jhuang
    """

    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR7', 'sqabgp3-VR8']
        # config VR4 as iBGP
        self.nbr_asn[4] = self.bgp_asn[0]
        self.sp_bgp_ka = 60
        self.sp_bgp_ht = 180
        self.vr_bgp_ka = 60
        self.vr_bgp_ht = 180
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
                    [self.vr4_g1, self.nbr_asn[4], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[4], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], 0, self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr8_g2, self.nbr_asn[8], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], 0, self.sp_bgp_ka, self.sp_bgp_ht]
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
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Random to test: 0 is to disable BGP Neighbor, or 1 is to pull out the interface
        self.step.genStep("Random to test: 0 is to Disable BGP Neighbor VR2, or 1 is to Disable Interface VR2 G2")
        self.disable_nbr_or_interface = random.randint(0, 1)
        self.step.genInfo("disable_nbr_or_interface: %s" % self.disable_nbr_or_interface)

    def before(self):
        self.createTunnels()

    def verifyBGPAdvertise(self):
        self.step.genStep("Get all subnet on local appliance ECVA")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])

        self.step.genStep("Routes forwarded to eBGP Branch peer(VR1) should honor route export policies")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr1 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr1_g2)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr1_subnet = getVRRoutes(self.vrs[0]['vr_sess'], loops=12)
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr1, vr1_subnet)
        assert_true(ret)
        self.step.genStep("Verify Appliance ECVA should learn all routes from peer VR1")
        vr1_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecva_wan0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr1_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Routes forwarded to eBGP Branch-Transit peer(VR2) should honor route export policies")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr2 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr2_g2)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr2_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=12)
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr2, vr2_subnet)
        assert_true(ret)
        self.step.genStep("Verify Appliance ECVA should learn all routes from peer VR2")
        vr2_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecva_wan1)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr2_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Routes forwarded to eBGP PE-Router peer(VR3) should honor route export policies")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr3 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr3_g1)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr3_subnet = getVRRoutes(self.vrs[2]['vr_sess'], loops=12)
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr3, vr3_subnet)
        assert_true(ret)
        self.step.genStep("Verify Appliance ECVA should learn all routes from peer VR3")
        vr3_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[2]['vr_sess'], self.ecva_lan0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr3_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Routes forwarded to iBGP Branch peer(VR4) should honor route export policies")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        subnet_export_to_vr4 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr4_g1)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        vr4_subnet = getVRRoutes(self.vrs[3]['vr_sess'], loops=12)
        ret = self.BGPCli.verifySubnetExported(subnet_export_to_vr4, vr4_subnet)
        assert_true(ret)
        self.step.genStep("Verify Appliance ECVA should learn all routes from peer VR4")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        vr4_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[3]['vr_sess'], self.ecva_lan1)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr4_adv_subnet, sp_subnet)
        assert_true(ret)

    def modifyBGPConfig(self):
        exp_nbr_to_vr2_state = 'Idle'
        if self.disable_nbr_or_interface == 0:
            self.step.genStep("Admin Down BGP peer to VR2")
            self.spsessions[0].execute('bgp neighbor %s disable' % self.vr2_g2)
            exp_nbr_to_vr2_state = 'Admin Down'
        elif self.disable_nbr_or_interface == 1:
            self.step.genStep("Disable interface VR2 G2")
            enableDisableVRInterface(self.vrs[1]['vr_sess'], 'disable', 2)
            exp_nbr_to_vr2_state = 'Active'
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.verifyBGPStatus(0, self.vr2_g2, exp_nbr_to_vr2_state)

        self.step.genStep("Verify VR2 routes should be withdrawn")

        self.step.genStep("1).Confirm no bgp learned routes from Appliance ECVA on VR2")
        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecva_wan1)
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_equal(subnet_cnt, 0)
        if self.disable_nbr_or_interface == 0:
            self.step.genStep("2).Confirm no bgp learned routes from VR2 on Appliance ECVA")
            subnet_import_from_vr2 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
            assert_equal(0, len(subnet_import_from_vr2))
        else:
            self.step.genStep("2).Confirm all bgp learned routes from VR2 on Appliance ECVA are DOWN")
            applianceCliToShell(self.spsessions[0])
            vr2_cmd_down = "sc sh subnet dump | grep 'LRN_BGP' | grep ',%s' | grep 'flags:DOWN' | wc -l" % self.vr2_g2
            subnet_import_from_vr2_down = self.spsessions[0].execute(vr2_cmd_down, timeout=60)
            vr2_cmd_up = "sc sh subnet dump | grep 'LRN_BGP' | grep ',%s' | grep 'flags:UP' | wc -l" % self.vr2_g2
            subnet_import_from_vr2_up = self.spsessions[0].execute(vr2_cmd_up, timeout=60)
            applianceShellToCli(self.spsessions[0])
            assert_true(int(subnet_import_from_vr2_down) >= 0 and int(subnet_import_from_vr2_up) == 0)

        if self.disable_nbr_or_interface == 0:
            self.step.genStep("Admin Up BGP peer to VR2")
            self.spsessions[0].execute('bgp neighbor %s enable' % self.vr2_g2)
        elif self.disable_nbr_or_interface == 1:
            self.step.genStep("Enable interface VR2 G2")
            enableDisableVRInterface(self.vrs[1]['vr_sess'], 'enable', 2)
            self.restoreInterfaces('wan1')

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        self.verifyBGPStatus(0, self.vr2_g2, 'Established')

        self.step.genStep("Verify VR2 routes should be re-advertised")

        self.step.genStep("3).Confirm have bgp learned routes from Appliance ECVA on VR2")
        ret = getVRRoutesLearnedFromNeighbor(self.vrs[1]['vr_sess'], self.ecva_wan1)
        subnet_cnt = int(re.findall(r'Total number of prefixes\s+(.*\d+)', ret, re.M)[0])
        assert_true(subnet_cnt > 0)
        if self.disable_nbr_or_interface == 0:
            self.step.genStep("4).Confirm have bgp learned routes from VR2 on Appliance ECVA")
            subnet_import_from_vr2 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
            assert_true(len(subnet_import_from_vr2) > 0)
        else:
            self.step.genStep("4).Confirm all bgp learned routes from VR2 on Appliance ECVA are UP")
            applianceCliToShell(self.spsessions[0])
            vr2_cmd_down = "sc sh subnet dump | grep 'LRN_BGP' | grep ',%s' | grep 'flags:DOWN' | wc -l" % self.vr2_g2
            subnet_import_from_vr2_down = self.spsessions[0].execute(vr2_cmd_down, timeout=60)
            vr2_cmd_up = "sc sh subnet dump | grep 'LRN_BGP' | grep ',%s' | grep 'flags:UP' | wc -l" % self.vr2_g2
            subnet_import_from_vr2_up = self.spsessions[0].execute(vr2_cmd_up, timeout=60)
            applianceShellToCli(self.spsessions[0])
            assert_true(int(subnet_import_from_vr2_down) == 0 and int(subnet_import_from_vr2_up) > 0)

        self.verifyBGPAdvertise()

    def after(self):
        if self.disable_nbr_or_interface == 0:
            self.step.genStep("Admin Up BGP peer to VR2")
            self.spsessions[0].execute('bgp neighbor %s enable' % self.vr2_g2)
        elif self.disable_nbr_or_interface == 1:
            self.step.genStep("Enable interface VR2 G2")
            enableDisableVRInterface(self.vrs[1]['vr_sess'], 'enable', 2)
            self.restoreInterfaces('wan1')

    def restoreInterfaces(self, interfaceName='wan1'):
        if_rtr = 'rtr4'
        self.step.genStep('Remove interface %s from Deployment' % interfaceName)
        self.spsessions[0].execute('no system router %s' % if_rtr, timeout=60)
        time.sleep(10)
        self.step.genStep('Re-add interface %s to Deployment' % interfaceName)
        self.spsessions[0].execute('system router %s create interface %s wan' % (if_rtr, interfaceName), timeout=60)
        time.sleep(10)
        matched_str = 'system router %s ip' % if_rtr
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if matched_str in x]
        list(map(lambda x: self.spsessions[0].execute(x, timeout=60), cmds))
        time.sleep(60)
        self.rebootAppliance(0)

    def test_ILRMVerifyRouteChangesAfterEnableDisableBGPNeighbor(self):
        self.beyond_819x = compareApplianceVersion(self.spsessions[0], '8.1.9')
        if self.beyond_819x:
            self.step.genStep('VXOA-50675 does not exist in 8.1.9.x release as we have changed the architecture.')
            self.systemVxoaBGPPhaseTwoTemp()
        else:
            self.step.genStep('This case does not support on 8.1.7.x due to VXOA-50675')
