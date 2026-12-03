from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64
import sys
import lab_credentials

class SystemVxoaIPSLABridgeTemp(FlowsHelpers,DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Enable subnet on both appliances
    2. Set IP SLA rule
    3. Shut down interface
    4. Check whether the settings are in effect.
    5. Up interface
    6. Restore the original Settings
    author: jli
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.interval = None
        self.attributes_type = None
        self.up_action = None
        self.dn_action = None
        self.monitor_type = None
        self.action_port = None
        self.delta  = None

        #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga_bvi0_ip = self.tb_para['SP1_APPIP']
        self.tgb_bvi0_ip = self.tb_para['SP2_APPIP']

        #self.ip_monitor_ip = self.tb_para['SP2_APPIP']
        self.ip_monitor_ip = self.tb_para['WANEM_DPIP1']

        self.metric_default = 50
        self.monitor_port = None
        self.dec_prio = None
        self.sp_version = getApplianceVersion(self.spsessions[0], 'first_3d_int')
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None


        if self.sp_version > 814 or self.sp_version == 000:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.init()

    def systemVxoaIPSLABridgeTemp(self):
        self.createIPSecTunnels()
        assert_true(self.__verifyTunnelStatus())
        self.__enableLocalSubnets()

        self.before()
        self.configIPSLAForPing()
        self.checkIPSLAStateUp()
        self.shutdownInterfaceForPing()
        self.checkIPSLAStateDown()
        self.checkDownResults()
        self.upInterfaceForPing()
        self.checkIPSLAStateUp()
        self.checkUpResults()
        self.after()

    def configIPSLAForPing(self):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        sess = self.spsessions[0]

        if self.attributes_type == 'subnet-rmv':
            sess.execute('ip-tracking action %s attributes type=%s;port-name=%s' % (self.dn_action, self.attributes_type, self.action_port))
        elif self.attributes_type == 'subnet-metric':
            sess.execute('ip-tracking action %s attributes type=%s;delta=%s' % (self.dn_action, self.attributes_type, self.delta))
        elif self.attributes_type == 'subnet-share':
            sess.execute('ip-tracking action %s attributes type=%s' % (self.dn_action, self.attributes_type))
        else:
            sess.execute('ip-tracking action %s attributes type=%s;tun-alias=test_aa' % (self.dn_action, self.attributes_type))
            self.attributes_type = self.drive_data['attributes_type'][5]
            sess.execute('ip-tracking action %s attributes type=%s;tun-alias=test_aa' % (self.up_action, self.attributes_type))

        sess.execute('ip-tracking manager %s attributes operation=%s;up-action=%s;dn-action=%s;interval=%s' % (self.mgr_ip_monitor, self.opr_ip_monitor, self.up_action, self.dn_action, self.interval))
        sess.execute('ip-tracking operation %s attributes type=%s;ip-monitor-ip=%s;ka=1;up-thresh=1;dn-thresh=30;port-name=%s' % (self.opr_ip_monitor, self.monitor_type, self.ip_monitor_ip, self.monitor_port))


    def getIPTrackingStatus(self):
        sess = self.spsessions[0]

        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()

        return status

    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(2)
        assert_true(False, "Status is not Up over 30 times.")

    def shutdownInterfaceForPing(self):
            self.step.genStep('Shut down interface on eth1 of wanem')
            interfaceDownCmd = 'ifdown eth1'
            self.step.genInfo(interfaceDownCmd)
            self.wanemsession.execute(interfaceDownCmd)

    def checkDownResults(self):
        pass

    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down ")
                return
            else:
                time.sleep(2)
        assert_true(False, "Status is not Down over 30 times.")

    def upInterfaceForPing(self):
            self.step.genStep('Up interface on eth1 of wanem')
            interfaceUpCmd = 'ifup eth1'
            self.step.genInfo(interfaceUpCmd)
            self.wanemsession.execute(interfaceUpCmd)

    def checkUpResults(self):
        pass

    def deleteIPSLARule(self):
        sess = self.spsessions[0]
        mgr_monitor = self.mgr_ip_monitor
        opr_monitor = self.opr_ip_monitor

        self.step.genStep('Delete IP SLA on appliance')
        sess.execute('no ip-tracking action %s' % self.dn_action)
        if self.attributes_type == 'tun-up':
            sess.execute('no ip-tracking action %s' % self.up_action)
        if self.up_action == 'UP_ACTION_tun-up_6':
            sess.execute('no ip-tracking action %s' % self.up_action)
        sess.execute('no ip-tracking manager %s' % mgr_monitor)
        sess.execute('no ip-tracking operation %s' % opr_monitor)
        time.sleep(10)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def createPassthroughTunnel(self):
        self.step.genStep('Create Passthrough Tunnel on appliance')
        sess = self.spsessions[0]
        sess.execute('interface tunnel test_aa create %s %s 32 auto no_encap' % (self.tga_bvi0_ip, self.tgb_bvi0_ip))
        sess.execute('interface tunnel test_aa admin up')
        time.sleep(10)

        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Passthrough tunnels are created and up/active.")
        else:
            assert_true(False, 'The passthrough tunnel is not UP.')

    def deletePassthroughTunnel(self):
        self.step.genStep('Delete Passthrough Tunnel on appliance')
        sess = self.spsessions[0]
        sess.execute('no interface tunnel test_aa')
        time.sleep(10)

    def getVRRPstatus(self):
        self.step.genStep('Get the current status of VRRP:')
        sess = self.spsessions[0]
        response = sess.execute('show vrrp brief')
        lines = response.split("\r\n")
        lines_count = len(lines)
        default_prio = None
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                if row[0]:
                    self.step.genStep('In group %s, Interface %s - Priority is %s, State is %s' % (row[1], row[0], row[8], row[6]))
                    if row[0] == self.action_port:
                        default_prio = row[8]
                else:
                    assert_true(False, 'VRRP function does not work.')
        return default_prio

    def createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tga_bvi0_ip.strip() if i == 0 else self.tgb_bvi0_ip.strip()
            remote_ip = self.tgb_bvi0_ip.strip() if i == 0 else self.tga_bvi0_ip.strip()
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)

            if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                if i == 0:
                    name="a_to_b"
                    auto5_tunnel = {
                        "tunnelUi_5": {"alias": name, "mode": "ipsec", "source": local_ip, "destination": remote_ip,
                                       "admin": "up",
                                       "pkt": {"fec_enable_str": "disable", "reorder_wait": 100, "fec_reset_intvl": 10,
                                               "fec_max_ratio": 10, "fec_min_ratio": 0},
                                       "threshold": {"retry_count": 30, "fastfail": 0, "latency": 0, "loss": 0,
                                                     "jitter": 0, "fastfail-wait-base": 150, "fastfail-wait-rtt": 2},
                                       "ctrl_pkt": {"dscp": "be"}, "auto_mtu": True, "max_bw_auto": True, "min_bw": 100,
                                       "udp_dest_port": 4163, "udp_flows": 256, "ipsec_enable": True,
                                       "ipsec": {"security": {"ah": {"algorithm": "sha1"}, "esp": {"algorithm": ""}},
                                                 "lifetime": 360, "lifebytes": 0, "pfs": True, "pfsgroup": "14",
                                                 "ike_aalg": "sha1", "ike_ealg": "default", "dhgroup": "14",
                                                 "ike_lifetime": 360, "dpd_delay": 10, "dpd_retry": 3,
                                                 "id_type": "address", "id_str": "", "exchange_mode": "main",
                                                 "ike_version": 1, "ike_id_local": "", "ike_id_remote": ""},
                                       "ipsec_arc_window": "1024", "presharedkey": lab_credentials.get('ipsec_psk')}}
                    appliancePost("addMultipleTunnels", auto5_tunnel)
                else:
                    name="b_to_a"
                    auto5_tunnel = {
                        "tunnelUi_5": {"alias": name, "mode": "ipsec", "source": local_ip, "destination": remote_ip,
                                       "admin": "up",
                                       "pkt": {"fec_enable_str": "disable", "reorder_wait": 100, "fec_reset_intvl": 10,
                                               "fec_max_ratio": 10, "fec_min_ratio": 0},
                                       "threshold": {"retry_count": 30, "fastfail": 0, "latency": 0, "loss": 0,
                                                     "jitter": 0, "fastfail-wait-base": 150, "fastfail-wait-rtt": 2},
                                       "ctrl_pkt": {"dscp": "be"}, "auto_mtu": True, "max_bw_auto": True, "min_bw": 100,
                                       "udp_dest_port": 4163, "udp_flows": 256, "ipsec_enable": True,
                                       "ipsec": {"security": {"ah": {"algorithm": "sha1"}, "esp": {"algorithm": ""}},
                                                 "lifetime": 360, "lifebytes": 0, "pfs": True, "pfsgroup": "14",
                                                 "ike_aalg": "sha1", "ike_ealg": "default", "dhgroup": "14",
                                                 "ike_lifetime": 360, "dpd_delay": 10, "dpd_retry": 3,
                                                 "id_type": "address", "id_str": "", "exchange_mode": "main",
                                                 "ike_version": 1, "ike_id_local": "", "ike_id_remote": ""},
                                       "ipsec_arc_window": "1024", "presharedkey": lab_credentials.get('ipsec_psk')}}
                    appliancePost("addMultipleTunnels", auto5_tunnel, other_app='yes')
            else:
                sess.execute("interface tunnel %s create appliance-ip %s" % (name, remote_ip))
                sess.execute("interface tunnel %s ipsec enable" % name)
                sess.execute("interface tunnel %s admin up" % name)
                sess.execute("write memory")
        time.sleep(60)

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(20):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def restoreInterfaces(self):
        sess = self.spsessions[0]
        cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x or "vrrp" in x]
        list(map(lambda x: sess.execute('no system router rtr%s' % x), list(range(1,3))))
        list(map(lambda x: sess.execute(x), cmds))
        sess.execute('write memory')
        time.sleep(30)

    def getMetrics(self, response):
        lines = response.splitlines()
        metrics = []
        for line in lines:
            if line.strip().startswith("10."):
                fields = line.split()
                if len(fields) > 2:
                    metrics.append(fields[1])
        return metrics

    def createTunnelTest(self):
        self.spsessions[0].execute(("interface tunnel test create " + lab_credentials.get('ip_1308') + " " + lab_credentials.get('ip_1309')))
        self.spsessions[1].execute(("interface tunnel test create " + lab_credentials.get('ip_1309') + " " + lab_credentials.get('ip_1308')))

        self.spsessions[0].execute("interface tunnel test ipsec enable")
        self.spsessions[1].execute("interface tunnel test ipsec enable")

        self.spsessions[0].execute("interface tunnel test admin up")
        self.spsessions[1].execute("interface tunnel test admin up")


    def tearDown_Case(self):
        self.deletePassthroughTunnel()

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            # self.__enableLocalSubnets('disable')
            self.upInterfaceForPing()
            self.restoreInterfaces()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)