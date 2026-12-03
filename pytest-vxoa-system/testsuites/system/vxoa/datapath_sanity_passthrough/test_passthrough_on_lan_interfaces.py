import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_passthrough_nat,
    pytest.mark.test_passthrough_on_lan_interfaces
]
class PassThroughOnLanInterfaces(TestCase):
    """
    vxoa-3548:PT Datapath - Ingress PT traffic on LAN interfaces
    Inline mode
    Ingress PT traffic on LAN interfaces and verify appliance sends PT traffic out on WAN0 interface only.
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.spa_wan1 = self.tb_para['SP3_APPIP']
        self.spb_wan1 = self.tb_para['SP4_APPIP']
        self.interfacesPairs = [[self.spa_wan0, self.spb_wan0],[self.spa_wan1, self.spb_wan1]]
        self.fCli = FlowsCli()
        self.other_app = 'no'
        self.aol_port = self.drive_data['aol_port'] #aol,5191
        self.cvs_port = self.drive_data['cvs_port'] #cvs,2401
        self.macAddr = None
        self.vxa_NAT_ip = self.drive_data['systest2_vxa_NAT_config'][0]
        #self.Mgmt_wanem='<redacted-ip>'
        self.NATip_wanem=self.drive_data['NATip_wanem'][0]
        self.sel_session = session.Traffic_Generator({'mgmt_addr':self.NATip_wanem, 'login':'root', 'password':lab_credentials.get('root_password')})

    def test_PassThroughOnLanInterfaces(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("Create two tunnels on both ends")
        self.tunnels = self.__createTunnels(self.spsessions)

        deleteRoutePolicies(self.spsessions[0])

        self.__verifyFlowOnlyWan0WithMgmt0()

        self.__getMgmt0MacAddr()

        self.step.genStep("Change the session from appliance A to NAT A")
        list(map(lambda x: x.close(), self.spsessions))
        self.sps[0]["mgmt_addr"] = self.vxa_NAT_ip
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #After disable mgmt0,the WebUI appliance A will not be allowed access
        self.__DisableMgmt0()
        #self.__Disablewanemeth0()

        #After disable mgmt0,the appliance A will not be allowed access,need to restoreMgmt0 by other way.

        self.spsessions[0].execute('wr mem')
        self.spsessions[0].execute('reboot')
        time.sleep(60)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.__verifyFlowOnlyWan0WithoutMgmt0()

    def __verifyFlowOnlyWan0WithMgmt0(self):
        # Enable 'Automatically include local subnets'
        self.__enableLocalSubnets('enable')
        self.__verifyTunnelUp()
        self.__verifyFlow()

    def __verifyFlowOnlyWan0WithoutMgmt0(self):
        #self.__enableLocalSubnets('enable')
        #self.__verifyTunnelUp()
        self.__verifyFlow()

    def __getMgmt0MacAddr(self):
        initList = self.sps[0]['init_script'].split('\r\n')
        for initEle in initList:
            tmpMacAddr = re.findall(r"interface mgmt0 mac address (.*)", initEle)
            if tmpMacAddr != []:
                self.macAddr = tmpMacAddr[0]
                break
        self.step.genStep("Get mgmt0 mac address %s" %(self.macAddr))

    def __DisableMgmt0(self):
        self.step.genStep("Use CLI command to set mgmt0 mac address unassigned")
        self.spsessions[0].execute('no int mgmt0 dhcp')
        self.spsessions[0].execute('no int mgmt0 mac address')
        self.spsessions[0].execute('int mgmt0 shutdown')
        # self.spsessions[0].execute('wr mem')
        # self.spsessions[0].execute('reboot')
        # time.sleep(60)


    def __restoreMgmt0(self):
        if self.macAddr != None:
            #After disable mgmt0,the WebUI appliance A will not be allowed access
            self.step.genStep("Use CLI command to set mgmt0 mac address")
            self.spsessions[0].execute('int mgmt0 dhcp')
            self.spsessions[0].execute('interface mgmt0 mac address %s'%(self.macAddr))
            self.spsessions[0].execute('no int mgmt0 shutdown')
            self.spsessions[0].execute('wr mem')
            self.spsessions[0].execute('int mgmt0 dhcp renew')
            self.spsessions[0].execute('reboot')
            time.sleep(60)

    def __Disablewanemeth0(self):
        self.step.genStep("set wanem eth0 down")
        self.sel_session.execute('ifdown eth0')
        time.sleep(30)

    def __restorewanemth0(self):
        self.sel_session = session.Traffic_Generator({'mgmt_addr':self.NATip_wanem, 'login':'root', 'password':lab_credentials.get('root_password')})
        self.step.genStep("set wanem eth0 up")
        self.sel_session.execute('ifup eth0')
        time.sleep(30)

    def __createTunnels(self, spsessions):
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up
        self.step.genStep("Use CLI to create tunnels using the interfaces.")
        tunnel_names = []
        int_pairs = self.interfacesPairs
        for i,sess in enumerate(spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            names = []
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                names.append(tunnel_name)
                sess.execute("interface tunnel %s create %s %s" % (tunnel_name, local_ip, remote_ip))
                #sess.execute("interface tunnel %s ipsec enable" % tunnel_name)
                sess.execute("interface tunnel %s admin up" % tunnel_name)
            tunnel_names.append(names)
        return tunnel_names

    def __verifyTunnelUp(self):
        # Tunnels are created and up/active
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in self.spsessions:
            count = 0
            for i in range(10):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == len(self.interfacesPairs):
                    break
                time.sleep(10)
            assert_equal(count, len(self.interfacesPairs))

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def __verifyFlowDetails(self, port):
        flow = self.fCli.flows['Flows'][0]
        self.step.genInfo('Flow table: %s' % flow)
        actual_flow = [flow["protocol"], flow["tunnel"]]
        expect_flow = [['tcp',self.tunnels[1][0]], ['tcp', self.tunnels[1][1]]]
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        #assert_equal(actual_flow, expect_flow)
        assert_true(actual_flow in expect_flow)

    def __verifyFlow(self):
        self.step.genStep("verify appliance sends PT traffic out on WAN0 interface only")
        self.step.genStep('Verify flow table is empty')
        assert_true(self.fCli.verifyFlowsCount(self.spsessions[1], expected=0, ports=[self.aol_port,self.cvs_port]))

        self.step.genStep('Send tcp traffic and verify flow is displayed by port %s' % (self.aol_port))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.aol_port)
        time.sleep(30)
        assert_true(self.fCli.verifyFlowsCount(self.spsessions[1], expected=1, ports=self.aol_port))

        self.__verifyFlowDetails(self.aol_port)

        self.step.genStep('Send tcp traffic and verify flow is displayed by port %s' % (self.cvs_port))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.cvs_port)
        time.sleep(30)
        assert_true(self.fCli.verifyFlowsCount(self.spsessions[1], expected=1, ports=self.cvs_port))

        self.__verifyFlowDetails(self.cvs_port)

        self.step.genStep('Stop flow')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

    def tearDown(self):
        try:
            self.__restoreMgmt0()
            #self.__restorewanemth0()
            self.step.genStep("Abort the traffics generated by iperf")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.__enableLocalSubnets('disable')
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            self.sel_session.close()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
