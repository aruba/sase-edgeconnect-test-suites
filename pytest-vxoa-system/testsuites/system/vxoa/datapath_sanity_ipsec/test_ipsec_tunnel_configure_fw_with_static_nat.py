import pytest
from api.common.apmgm_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_ipsec_nat,
    pytest.mark.test_ipsec_tunnel_configure_fw_with_static_nat
]
class IPSecTunnelConfigureFWWithStaticNATP(FlowsCli,TestCase):
    """
    vxoa-3573:IPSec Tunnel - Configure FW with static NAT for appliance internal IP
    1.create tunnels in ipsec mode on both appliances(using wan interafce ip as source ip, the peer NAT ip as destination )ip
    2 create route policies using internal IP (appliance lan side ip) on both appliances
    3 send traffic from lan0 side of the appliance
    4 verify the traffic goes out the appliance NAT external ip
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_ip = self.tb_para['SP1_APPIP'].strip()#spa_wan0
        self.spa_nat_ip = self.tb_para['SP1_NAT'].strip()#spa_nat
        self.spb_ip = self.tb_para['SP2_APPIP'].strip()#spb_wan0
        self.spb_nat_ip = self.tb_para['SP2_NAT'].strip()#spb_nat

        # default ports for testing
        self.ports = [['0']]
        # flows
        self.flowscli = FlowsCli()

    def test_IPSecTunnelConfigureFWWithStaticNATP(self):
        self.step.genStep("Create IPsec tunnels")
        self.tunnels = self.__createIPSecTunnels()

        #Verify that tunnel state changes to up
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))

        self.__configRoutePolicies()

        self.__verifyFlowOK()

    #Create IPSec Tunnel between SP1 and SP2
    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
         # remove route before reset tunnel
        self.step.genStep('Delete all Route Policies')
        for sess in self.spsessions:
            deleteRoutePolicies(sess)
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create ipsec tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.spa_ip if i == 0 else self.spb_ip
            remote_ip = self.spb_nat_ip if i == 0 else self.spa_nat_ip
            local_public_ip = self.spa_nat_ip if i == 0 else self.spb_nat_ip
            name = "%s_tunnel" % (hostname)
            self.step.genInfo("%s_tunnel   local ip: %s  remote ip: %s" % (name, local_ip, remote_ip))
            tunnel_names.append(name)
            # sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            # sess.execute("interface tunnel %s ipsec enable" % name)
            # sess.execute("interface tunnel %s admin up" % name)
            sess.execute("interface tunnel %s create appliance-ip %s" % (name, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % (name))
            # Added IKE identifier beyond <redacted-ip> and <redacted-ip> - VXOA-61247
            sess.execute("interface tunnel %s ipsec ike-id-local %s" % (name, local_public_ip))
            sess.execute("interface tunnel %s admin up" % name)
        return tunnel_names

    def __verifyTunnelStatus(self, status):
        for i in range(10):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def __getLan0Subnet(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".0"

    def __configRoutePolicies(self):
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            #appliance lan side ip
            self.spa_lan0_subIP = self.__getLan0Subnet(self.tb_para['SP1_VLAN0'])
            self.spb_lan0_subIP = self.__getLan0Subnet(self.tb_para['SP2_VLAN0'])
            sour_ip = self.spa_lan0_subIP if i == 0 else self.spb_lan0_subIP
            dest_ip = self.spb_lan0_subIP if i == 0 else self.spa_lan0_subIP
            self.step.genStep('Create route policies using internal IP on %s. source ip:%s dest ip:%s' % (hostname, sour_ip, dest_ip))
            #route-map map1 100 match matchstr src_ip:<redacted-ip>/24,dst_ip:<redacted-ip>/24
            sess.execute('route-map map1 100 match matchstr src_ip:%s/24,dst_ip:%s/24' % (sour_ip,dest_ip))
            sess.execute('route-map map1 100 set tunnel %s if-down pass-through' % self.tunnels[i])
            sess.execute('wr mem')

    def __abortFlow(self):
        self.step.genStep("Stop the traffic.")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])

    def __verifyFlowOK(self):
        self.__abortFlow()

        self.step.genStep("Send traffic from tga to tgb, it should get response from peer.")
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(20)
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[0],
                                                   expected=1,
                                                   ports=self.ports[0],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))

        pingAbort(self.tgs[0])

        self.step.genStep("Send traffic from tgb to tga,it should work normally")
        pinging(self.tgs[1], self.tgs[0])
        time.sleep(20)
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[0],
                                                   expected=1,
                                                   ports=self.ports[0],
                                                   src_ip=self.tgs[0]['datapath_ip'],
                                                   dst_ip=self.tgs[1]['datapath_ip']))
        self.__abortFlow()

    def tearDown(self):
        try:
            self.__abortFlow()
            # remove route before reset tunnel
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
