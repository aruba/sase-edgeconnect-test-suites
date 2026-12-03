import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.junipercli import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_43650
]
class Test_BGP_Bug_Fixed_43650(TestCase):
    """
    VXOA-46332: Some bgp learned routes are not being advertised to Juniper device
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site1-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s1_wan0 = self.tb_params['site1-ecv-wan0-ip']
        self.s1_lan0 = self.tb_params['site1-ecv-lan0-ip']
        self.s1_lan1 = self.tb_params['site1-ecv-lan1-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.vr5_g1 = self.tb_params['VR5-G1']
        self.vrx_g1 = self.tb_params['vSRX-GE_0_0_1']
        # Auto Subnet
        self.dc_wan0_sn = re.findall(r'.*\.', self.dc_wan0)[0] + '0/24'
        self.dc_lan0_sn = re.findall(r'.*\.', self.dc_lan0)[0] + '0/24'
        self.dc_lan1_sn = re.findall(r'.*\.', self.dc_lan1)[0] + '0/24'
        self.s1_wan0_sn = re.findall(r'.*\.', self.s1_wan0)[0] + '0/24'
        self.s1_lan0_sn = re.findall(r'.*\.', self.s1_lan0)[0] + '0/24'
        self.s1_lan1_sn = re.findall(r'.*\.', self.s1_lan1)[0] + '0/24'
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s1', self.dc_wan0, self.s1_wan0, 0],
            ['s1_dc', self.s1_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # VRs
        self.vrs_name = ['VR3-DC', 'VR4-DC', 'VR5-Site1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on DC-ECV
        self.dc_bgp_enable = 'enable'
        self.dc_bgp_asn = 100
        self.dc_bgp_router_ip = self.dc_wan0
        self.dc_bgp_redistribute = 'enable'
        # BGP config on Site1-ECV
        self.s1_bgp_enable = 'enable'
        self.s1_bgp_asn = 110
        self.s1_bgp_router_ip = self.s1_wan0
        self.s1_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.dc_bgp_enable, self.dc_bgp_asn, self.dc_bgp_router_ip, self.dc_bgp_redistribute],
            [self.s1_bgp_enable, self.s1_bgp_asn, self.s1_bgp_router_ip, self.s1_bgp_redistribute]
        ]
        # eBGP Branch on DC-ECV Lan0 to VR3-G1
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # eBGP Branch-transit on DC-ECV Lan1 to VR4-G1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch-transit'
        self.vr4_export = 4294967295
        self.vr4_pwd = genRandomChar("alphabet", 8)
        # eBGP Branch on Site1-ECV Lan1 to VR5-G1
        self.vr5_ip = self.vr5_g1
        self.vr5_asn = 112
        self.vr5_import = 'enable'
        self.vr5_metric = 0
        self.vr5_type = 'Branch'
        self.vr5_export = 4294967295
        self.vr5_pwd = genRandomChar("alphabet", 8)
        # eBGP Branch on Site1-ECV wan0 to vSRX
        self.vrx_ip = self.vrx_g1
        self.vrx_asn = 111
        self.vrx_import = 'enable'
        self.vrx_metric = 0
        self.vrx_type = 'Branch'
        self.vrx_export = 4294967295
        # config without md5 password
        self.vrx_pwd = ''
        # BGP Peers
        self.dc_bgp_nbr = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr4_ip, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.vr4_pwd]
        ]
        self.s1_bgp_nbr = [
            [self.vr5_ip, self.vr5_asn, self.vr5_import, self.vr5_metric, self.vr5_type, self.vr5_export, self.vr5_pwd],
            [self.vrx_ip, self.vrx_asn, self.vrx_import, self.vrx_metric, self.vrx_type, self.vrx_export, self.vrx_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        # Added static ip routes on VRs
        self.vr_static_routes = [(lab_credentials.get('ip_2454')), (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_2573'))]
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr3_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_lan0, self.dc_bgp_asn, self.vr3_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[0]
            },
            '1': {
                'asn': self.vr4_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.dc_lan1, self.dc_bgp_asn, self.vr4_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[1]
            },
            '2': {
                'asn': self.vr5_asn,
                'adv': self.vr_bgp_redistribute,
                'local_pref': 0,
                'metric': 70,
                'neighbor': [
                    [self.s1_lan1, self.s1_bgp_asn, self.vr5_pwd, 60, 180, 0]
                ],
                'subnet': self.vr_static_routes[2]
            }
        }
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # vSRX connection
        self.step.genStep("Set SSH connect to vSRX1")
        self.jp_conf = self.drive_data['vSRX1']
        self.jp_sess = juniperCli({
            'mgmt_addr':self.jp_conf[0],
            'login':self.jp_conf[1],
            'password':self.jp_conf[2]
        })
        self.jp_bgp = [
            'set protocols bgp group external-peers type external',
            'set protocols bgp group external-peers neighbor %s peer-as %s' % (self.s1_wan0, self.s1_bgp_asn),
            'set protocols bgp group external-peers local-address %s' % self.vrx_g1,
            'set protocols bgp group external-peers export send-direct',
            'set policy-options policy-statement send-direct term local from protocol [direct local]',
            'set policy-options policy-statement send-direct term local then accept',
            'set policy-options policy-statement send-direct term static from protocol static',
            'set policy-options policy-statement send-direct term static then accept',
            'set policy-options policy-statement send-direct term default then accept',
            'set routing-options autonomous-system %s' % self.vrx_asn,
            'set routing-options router-id %s' % self.vrx_g1
        ]
        # Juniper device is using a 60 days Count-down License. Contact LabHelp/Brien if Expired
        # self.step.genWarning("Juniper device is using a 60 days Count-down License. Contact LabHelp/Brien if Expired")
        # self.jp_sess.execute(' ')
        # ret = self.jp_sess.execute('show system license')
        # self.step.genWarning(ret)
        # self.jp_sess.execute(' ')
        """
        Jirong:rel8.1 jhuang$ bgpvrx
        Warning: Permanently added '<redacted-ip>' (ECDSA) to the list of known hosts.
        --- JUNOS 15.1X49-D15.4 built 2015-07-31 02:20:21 UTC
        root@vSRX2% cli
        root@vSRX2> show system license 
        License usage: 
                                         Licenses     Licenses    Licenses    Expiry
          Feature name                       used    installed      needed 
          Virtual Appliance                     1            1           0    permanent
        
        Licenses installed: 
          License identifier: E420588955
          License version: 4
          Software Serial Number: 20150625
          Customer ID: vSRX-JuniperEval
          Features:
            Virtual Appliance - Virtual Appliance
              count-down, Original validity: 60 days
        
          License identifier: JUNOS575443337
          License version: 4
          Software Serial Number: 156344011000-gXjVz
          Customer ID: ECORG SYSTEMS, INC
          Features:
            Virtual Appliance - Virtual Appliance
              permanent
        
        root@vSRX2> 
        """
        ret2 = self.jp_sess.execute('show version brief')
        self.step.genInfo(ret2)
        self.vm_name = re.findall(r'Hostname:\s*(\w+)', ret2, re.M)[0]

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(20):
                response = sess.execute("show tunnel summary")

                response = response.split('----\r\n')[1]
                man_tunnel = []
                for i in response.split('\n'):
                    if not 'passThrough' in i:
                        man_tunnel.append(i)
                count = str(man_tunnel).count("Up - Active")

                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def test_BGP_Bug_Fixed_43650(self):
        # self.step.genStep("Check if %s run into 'gw:<redacted-ip> Next-hop unreachable'" % self.sp_name[1])
        # output = self.spsessions[1].execute('show subnet dump ipv4')
        # rows = output.split("\r\n")
        # reset_vsrx = 0
        # for num, row in enumerate(rows):
        #     if 'default via <redacted-ip>' in row.strip() and 'flags:DOWN' in row.strip():
        #         reset_vsrx = 1
        #         break
        # if reset_vsrx == 1:
        #     self.step.genStep("Power Off and then Power On vSRX1 to resolve next-hop unreachable")
        #
        #     self.step.genStep("Login host via vSphere client.")
        #     self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1],
        #                               self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])
        #     self.vmInst.vSphereLogin()
        #     self.step.genStep("Sleep 30 seconds to login")
        #     time.sleep(30)
        #     self.step.genStep("Power Off %s." % self.vm_name)
        #     self.vmInst.vSpherePower(self.vm_name, 0)
        #     self.step.genStep("Sleep 30 seconds to power off")
        #     time.sleep(30)
        #     self.step.genStep("Power On %s." % self.vm_name)
        #     self.vmInst.vSpherePower(self.vm_name, 1)
        #     self.step.genStep("Sleep 30 seconds to power on")
        #     time.sleep(30)
        #     self.step.genStep("Disconnect vSphere host.")
        #     self.vmInst.disconnectHost()
        #
        #     self.step.genStep("Sleep 120 seconds for vSRX1 beck online")
        #     time.sleep(120)
        #
        #     self.step.genStep("Regain SPs session")
        #     self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        #
        #     self.step.genStep("Regain vSRX1 session")
        #     self.jp_sess = juniperCli({
        #         'mgmt_addr': self.jp_conf[0],
        #         'login': self.jp_conf[1],
        #         'password': self.jp_conf[2]
        #     })

        self.step.genStep("Skip to configure BGP on vSRX, BGP is Enable on boot")
        configJuniperBGP(self.jp_sess, self.jp_bgp)

        self.vrs = createSpecificVRInfo(self.vrs_name)
        for key in self.bgp_on_vr:
            vr_name = self.vrs_name[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet)

        self.step.genStep("Configure BGP on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.dc_bgp_nbr)

        self.step.genStep("Configure BGP on Site1-ECV")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.s1_bgp_nbr)

        self.__configTunnels()

        for num, nbr in enumerate(self.dc_bgp_nbr):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.s1_bgp_nbr):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Verify BGP-Learned routes from vSRX1")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
        sp_subnet = self.BGPCli.getSubnet(self.spsessions[1])
        time.sleep(10)
        vr_subnet = getJuniperRoute(self.jp_sess)
        ret = self.BGPCli.verifySubnetImported(vr_subnet, self.vr_bgp_redistribute, sp_subnet)
        assert_true(ret)

        self.step.genStep("Verify route should be advertised to vSRX1")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
        sp_subnet_export = self.BGPCli.getExportSubnet(1, self.spsessions[1], self.vrx_ip)
        time.sleep(10)
        vr_subnet = getJuniperRoute(self.jp_sess)
        ret = self.BGPCli.verifySubnetExported(sp_subnet_export, vr_subnet)
        assert_true(ret)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close vSRX1.')
            self.jp_sess.close()

            self.step.genStep('Close other VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)