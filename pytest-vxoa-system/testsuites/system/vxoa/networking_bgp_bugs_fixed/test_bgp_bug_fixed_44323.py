import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44323
]
class Test_BGP_Bug_Fixed_44323(TestCase):
    """
    VXOA-46601: Routes learned from ebgp multi-hop away peer should be removed when peer isn't in established state.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR6-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr1_g1 = self.tb_params['VR1-G1']
        self.wanem_eth1 = self.tb_params['wanem-internet-eth1']
        self.wanem_eth3 = self.tb_params['wanem-internet-eth3']
        self.vr6_g1 = self.tb_params['VR6-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.dc_wan0
        self.bgp_redistribute = 'enable'        
        # BGP config
        self.beyond_9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        ]
        # BGP-Branch on DC-ECV Lan0 to VR3-G1
        self.vr6_ip = self.vr6_g1
        self.vr6_asn = 206
        self.vr6_import = 'enable'
        self.vr6_metric = 0
        self.vr6_type = 'Branch'
        self.vr6_export = 4294967295
        self.vr6_pwd = genRandomChar("alphabet", 8)
        self.vr6_multihop = 3
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr6_ip, self.vr6_asn, self.vr6_import, self.vr6_metric, self.vr6_type, self.vr6_export, self.vr6_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr6_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_wan0, self.bgp_asn, self.vr6_pwd, 60, 180, 0]
                ],
                'subnet': [(lab_credentials.get('ip_2602')), (lab_credentials.get('ip_0922'))]
            }
        }
        # Expected BGP Peer state
        self.expected_state = ['Established', 'Admin Down']
        # User subnet
        self.user_subnet = [
            [re.findall(r'.*\.', self.wanem_eth1)[0]+'0/24', self.vr1_g2],
            [re.findall(r'.*\.', self.wanem_eth3)[0]+'0/24', self.vr1_g2]
        ]
        # ip route on VR6
        self.vr_subnet = [
            [re.findall(r'.*\.', self.wanem_eth1)[0]+'0/24', self.wanem_eth3],
            [re.findall(r'.*\.', self.dc_wan0)[0]+'0/24', self.wanem_eth3]
        ]

    def test_BGP_Bug_Fixed_44323(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)

        for key in self.bgp_on_vr:
            vr_name = self.vrs_name[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet'][0]
            vr_nexthop = self.bgp_on_vr[str(key)]['subnet'][1]
            self.step.genStep("Configure eBGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_nexthop)

        self.step.genStep("Config ip route and eBGP Multihop on VR6")
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        for num, subnet in enumerate(self.vr_subnet):
            self.vrs[0]['vr_sess'].execute("no ip route %s" % subnet[0])
            self.vrs[0]['vr_sess'].execute(("ip route %s 255.255.255.0 %s") % (subnet[0], subnet[1]))
        self.vrs[0]['vr_sess'].execute("router bgp %s" % self.vr6_asn)
        self.vrs[0]['vr_sess'].execute("neighbor %s ebgp-multihop %s" % (self.dc_wan0, self.vr6_multihop))
        self.vrs[0]['vr_sess'].execute("end")
        self.vrs[0]['vr_sess'].execute("write", timeout=120)
        time.sleep(15)

        self.step.genStep("Add user subnet [%s] on DC-ECV for eBGP Multihop peer")
        for i, sn in enumerate(self.user_subnet):
            self.spsessions[0].execute('no subnet %s nexthop %s' % (sn[0],sn[1]))
            time.sleep(5)
            self.spsessions[0].execute('subnet %s nexthop %s advertize enable' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s advertize-bgp enable' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s advertize-ospf enable' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s comment ""' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s dir from-lan' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s exclude disable' % (sn[0],sn[1]))
            self.spsessions[0].execute('subnet %s nexthop %s metric 50' % (sn[0],sn[1]))

        self.spsessions[0].execute("wr m")
        self.step.genStep("Wait 15 seconds")
        time.sleep(15)

        self.step.genStep("Config eBGP Branch type peer on DC-ECV wan0 to VR6-G1")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)
        if self.beyond_9200:
            self.spsessions[0].execute('configure terminal')
            self.spsessions[0].execute('no bgp segment 0 neighbor %s single-hop'%self.bgp_nbr_on_dc_ecv[0][0])
        time.sleep(30)
        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[0]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[0])
            assert_true(ret)

        self.step.genStep("Verify BGP-Learned routes from VR6")
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[0])
        vr6_adv_subnet = getVRRoutesAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.dc_wan0)
        ret = self.BGPCli.verifyVRRoutesAdvertisedToSP(vr6_adv_subnet, sp_subnet)
        assert_true(ret)

        self.step.genStep("Admin Down BGP peer to VR6")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr6_g1)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state[1]))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state[1])
            assert_true(ret)

        self.step.genStep("Verify BGP-Learned routes from VR11 withdraw.")
        subnet_from_vr6 = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr6_ip)
        assert_equal(0, len(subnet_from_vr6))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove user subnet from DC-ECV for eBGP Multihop peer")
            for i, sn in enumerate(self.user_subnet):
                self.spsessions[0].execute('no subnet %s nexthop %s' % (sn[0], sn[1]))

            self.step.genStep("Remove eBGP Multihop peer and Disable BGP")
            self.spsessions[0].execute('no bgp neighbor %s' % self.vr6_g1)
            self.spsessions[0].execute('bgp disable')

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)