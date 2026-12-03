from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64
import sys
import session

class SystemVxoaIPSLATemp(FlowsHelpers,DhcpHelpers, unittest.TestCase):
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
        self.inc_prio = None
        self.default_prio = None


        #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        #self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tgs_info = createSpecificTgInfos(['offshore3-tga', 'offshore3-tga2', 'offshore3-tgb'], params_match_rule = 'full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tga2 = self.tgs_info[1]  # Traffic Generator A2
        self.tgb = self.tgs_info[2]  # Traffic Generator B
        #self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('a2'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('b2')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.tga_eth1_ip = self.tb_para['TG1_DPIP']
        self.wanem_eth2_ip = self.tb_para['wanem-eth2']
        self.spb_wan0_ip = self.tb_para['vxb-wan0-ip']
        self.spb2_wan0_ip = self.tb_para['vxb2-wan0-ip']
        self.vrrp_spb_lan0_ip = self.tb_para['VRRP_L']
        self.vrrp_spb_wan0_ip = self.tb_para['VRRP_W']
        self.ip_monitor_ip = self.tb_para['tgb-eth1']

        self.metric_default = 50
        self.monitor_label = None
        self.monitor_port = None
        self.dec_prio = None
        self.sp_version = getApplianceVersion(self.spsessions[2], 'first_3d_int')
        self.mgr_port_monitor = None
        self.opr_port_monitor = None
        self.mgr_ip_monitor = None
        self.opr_ip_monitor = None
        self.mgr_vrrp_monitor = None
        self.opr_vrrp_monitor = None

        # VMware ESXi
        self.vm_host = self.drive_data['vm_host'][0]
        self.vm_user = self.drive_data['vm_user'][0]
        self.vm_pwd = self.drive_data['vm_pwd'][0]
        self.vm_name = self.drive_data['vm_name'][0]
        self.vm_id = int(self.drive_data['vm_id'][0])
        self.vm_na_key_wan0 = int(self.drive_data['vm_na_key_wan0'][0])
        self.vm_na_key_lan0 = int(self.drive_data['vm_na_key_lan0'][0])
        self.step.genStep("SSH login to VMWare ESXi")
        self.vmware_sess = session.VMware_ESXi_Shell({
            'mgmt_addr': self.vm_host,
            'login': self.vm_user,
            'password': self.vm_pwd
        })
        ret = self.vmware_sess.execute("uname -a")
        self.step.genInfo("Setup, os3vsp: %s" % ret)

        if self.sp_version > 814 or self.sp_version == 000:
            self.step.genStep('Starting to test the function of IP SLA.')
        else:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.init()

        #self.restoreInterfaces()

    def systemVxoaIPSLATemp(self):
        self.createIPSecTunnels()
        assert_true(self.__verifyTunnelStatus())
        self.__enableLocalSubnets()
        self.monitorLabelIsMplsOrData()
        self.before()
        self.configIPSLA()
        self.checkIPSLAStateUp()
        self.shutdownInterface()
        time.sleep(5)
        self.checkIPSLAStateDown()
        self.checkDownResults()
        self.upInterface()
        time.sleep(5)
        self.checkIPSLAStateUp()
        self.checkUpResults()
        self.after()

    def configIPSLA(self):
        if self.monitor_type == 'port-monitor':
            self.configIPSLAForInterface()
        elif self.monitor_type == 'ip-monitor':
            self.configIPSLAForPing()
        else:
            self.configIPSLAForVrrp()

    def getMetrics(self, response):
        lines = response.splitlines()
        metric = []
        for line in lines:
            if line.strip().startswith("10."):
                metric.append(line.strip().split()[1])
        self.step.genInfo("All metrics: %s" % str(metric))
        return metric

    def monitorLabelIsMplsOrData(self):
        if self.monitor_label == 'MPLS':
            self.monitor_label_port = self.drive_data['monitor_label'][1]
            self.monitor_label_interface = self.drive_data['monitor_label'][2]
        else:
            self.monitor_label_port = self.drive_data['monitor_label'][4]
            self.monitor_label_interface = self.drive_data['monitor_label'][5]

    def configIPSLAForInterface(self):
        self.step.genStep('Add IP SLA rule for Interface monitor on appliance.')
        sess = self.spsessions[2]
        if self.attributes_type == 'vrrp-prio':
            if self.dec_prio != None:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;dec=%s' % (self.dn_action, self.attributes_type, self.action_port, self.dec_prio))
            else:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;inc=%s' % (self.dn_action, self.attributes_type, self.action_port, self.inc_prio))
        else:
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
        sess.execute('ip-tracking manager %s attributes operation=%s;up-action=%s;dn-action=%s;interval=%s' % (self.mgr_port_monitor, self.opr_port_monitor, self.up_action, self.dn_action, self.interval))
        if self.monitor_port:
            sess.execute('ip-tracking operation %s attributes type=%s;port-name=%s' % (self.opr_port_monitor, self.monitor_type, self.monitor_port))
        else:
            sess.execute('ip-tracking operation %s attributes type=%s;port-label=%s' % (self.opr_port_monitor, self.monitor_type, self.monitor_label_port))
        time.sleep(2)

    def configIPSLAForPing(self):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        sess = self.spsessions[2]

        if self.monitor_port == 'wan0' or self.monitor_label == 'MPLS':
            self.ip_monitor_ip = self.spb2_wan0_ip

        if self.attributes_type == 'vrrp-prio':
            if self.dec_prio != None:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;dec=%s' % (self.dn_action, self.attributes_type, self.action_port, self.dec_prio))
            else:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;inc=%s' % (self.dn_action, self.attributes_type, self.action_port, self.inc_prio))
        else:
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
        if self.monitor_port:
            sess.execute('ip-tracking operation %s attributes type=%s;ip-monitor-ip=%s;ka=1;up-thresh=1;dn-thresh=30;port-name=%s' % (self.opr_ip_monitor, self.monitor_type, self.ip_monitor_ip, self.monitor_port))
        else:
            sess.execute('ip-tracking operation %s attributes type=%s;ip-monitor-ip=%s;ka=1;up-thresh=1;dn-thresh=30;port-label=%s' % (self.opr_ip_monitor, self.monitor_type, self.ip_monitor_ip, self.monitor_label_port))


    def configIPSLAForVrrp(self):
        self.step.genStep('Add IP SLA rule for Interface monitor on appliance.')
        sess = self.spsessions[2]
        if self.attributes_type == 'vrrp-prio':
            if self.dec_prio != None:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;dec=%s' % (self.dn_action, self.attributes_type, self.action_port, self.dec_prio))
            else:
                sess.execute('ip-tracking action %s attributes type=%s;port-name=%s;inc=%s' % (self.dn_action, self.attributes_type, self.action_port, self.inc_prio))
        else:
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
        sess.execute('ip-tracking manager %s attributes operation=%s;up-action=%s;dn-action=%s;interval=%s' % (self.mgr_vrrp_monitor, self.opr_vrrp_monitor, self.up_action, self.dn_action, self.interval))
        if self.monitor_port:
            sess.execute('ip-tracking operation %s attributes type=%s;port-name=%s' % (self.opr_vrrp_monitor, self.monitor_type, self.monitor_port))
        else:
            sess.execute('ip-tracking operation %s attributes type=%s;port-label=%s' % (self.opr_vrrp_monitor, self.monitor_type, self.monitor_label_port))
        time.sleep(2)

    def getIPTrackingStatus(self):
        sess = self.spsessions[2]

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
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")

    def shutdownInterface(self):
        if self.monitor_type == 'port-monitor':
            self.shutdownInterfaceForPort()
        elif self.monitor_type == 'ping-monitor':
            self.shutdownInterfaceForPing()
        else:
            self.shutdownInterfaceForVRRP()

        time.sleep(10)

    def shutdownInterfaceForPort(self):
        if str(self.monitor_port).endswith('an0') or str(self.monitor_label_interface).endswith('an0'):
            if self.monitor_port == 'wan0' or self.monitor_label_interface == 'wan0':
                self.nic_name = 'wan0'
                self.nic_key = self.vm_na_key_wan0
                self.nic_desc = "Change the VM offshore3-vxb 'Network adapter 3' offshore3-Wan0_VXB to be disconnected"
            else:
                self.nic_name = 'lan0'
                self.nic_key = self.vm_na_key_lan0
                self.nic_desc = "Change the VM offshore3-vxb 'Network adapter 4' offshore3-Lan0_VXB to be disconnected"
            self.step.genStep(self.nic_desc)
            self.vmware_sess.execute("vim-cmd vmsvc/device.connection %s %s 0" % (self.vm_id, self.nic_key))
            time.sleep(30)
        else:
            # DO NOT USE ip link set because it will NOT restore ip route and interface_passthrough_tunnel ...
            sess = self.spsessions[2]
            self.step.genStep('Shut down interface')
            applianceCliToShell(sess)
            if self.monitor_port:
                sess.execute('ip link set %s down' % self.monitor_port)
            else:
                sess.execute('ip link set %s down' % self.monitor_label_interface)
            applianceShellToCli(sess)

    def shutdownInterfaceForPing(self):
        if self.monitor_port == 'wan0' or self.monitor_label == 'MPLS':
            self.shutdownInterfaceForPort()
        else:
            self.step.genStep('Shut down interface on eth1 of TGB')
            interfaceDownCmd = 'ifdown eth1'
            self.step.genInfo(interfaceDownCmd)
            self.tgb['tgsess'].execute(interfaceDownCmd)

    def shutdownInterfaceForVRRP(self):
        self.shutdownInterfaceForPort()

    def checkDownResults(self):
        pass

    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Down' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Down over 30 times.")

    def upInterface(self):
        if self.monitor_type == 'port-monitor':
            self.upInterfaceForPort()
        elif self.monitor_type == 'ping-monitor':
            self.upInterfaceForPing()
        else:
            self.upInterfaceForVRRP()

        time.sleep(10)

    def upInterfaceForPort(self):
        if str(self.monitor_port).endswith('an0') or str(self.monitor_label_interface).endswith('an0'):
            if self.monitor_port == 'wan0' or self.monitor_label_interface == 'wan0':
                self.nic_name = 'wan0'
                self.nic_key = self.vm_na_key_wan0
                self.nic_desc = "Change the VM offshore3-vxb 'Network adapter 3' offshore3-Wan0_VXB to be connected"
            else:
                self.nic_name = 'lan0'
                self.nic_key = self.vm_na_key_lan0
                self.nic_desc = "Change the VM offshore3-vxb 'Network adapter 4' offshore3-Lan0_VXB to be connected"
            self.step.genStep(self.nic_desc)
            self.vmware_sess.execute("vim-cmd vmsvc/device.connection %s %s 1" % (self.vm_id, self.nic_key))
            time.sleep(30)
        else:
            # DO NOT USE ip link set because it will NOT restore ip route and interface_passthrough_tunnel ...
            sess = self.spsessions[2]
            self.step.genStep('Up interface')
            applianceCliToShell(sess)
            if self.monitor_port:
                sess.execute('ip link set dev %s up' % self.monitor_port)
            else:
                sess.execute('ip link set dev %s up' % self.monitor_label_interface)
            applianceShellToCli(sess)

    def upInterfaceForPing(self):
        if self.monitor_port == 'wan0' or self.monitor_label == 'MPLS':
            self.upInterfaceForPort()
        else:
            self.step.genStep('Up interface on eth1 of TGB')
            interfaceUpCmd = 'ifup eth1'
            self.step.genInfo(interfaceUpCmd)
            self.tgb['tgsess'].execute(interfaceUpCmd)

    def upInterfaceForVRRP(self):
        self.upInterfaceForPort()

    def checkUpResults(self):
        pass

    def deleteIPSLARule(self):
        sess = self.spsessions[2]
        if self.mgr_port_monitor:
            mgr_monitor = self.mgr_port_monitor
            opr_monitor = self.opr_port_monitor
        elif self.mgr_ip_monitor:
            mgr_monitor = self.mgr_ip_monitor
            opr_monitor = self.opr_ip_monitor
        else:
            mgr_monitor = self.mgr_vrrp_monitor
            opr_monitor = self.opr_vrrp_monitor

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
        sess = self.spsessions[2]
        sess.execute('interface tunnel test_aa create %s %s 32 auto no_encap' % (self.spb_wan0_ip, self.spb2_wan0_ip))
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
        sess = self.spsessions[2]
        sess.execute('no interface tunnel test_aa')
        time.sleep(10)

    def getVRRPstatus(self):
        self.step.genStep('Get the current status of VRRP:')
        sess = self.spsessions[2]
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
        deleteTunnel([self.spsessions[2], self.spsessions[3]], wait_time=15)
        ipsec_preshared_key = genRandomChar('alphabet', 8)
        self.step.genStep('Use CLI to create a new ipsec tunnel between appliances.')
        for i,sess in enumerate([self.spsessions[2], self.spsessions[3]]):
            #hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.spb_wan0_ip.strip() if i == 0 else self.spb2_wan0_ip.strip()
            remote_ip = self.spb2_wan0_ip.strip() if i == 0 else self.spb_wan0_ip.strip()
            # name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            # sess.execute("interface tunnel %s create appliance-ip %s" % (name, remote_ip))
            # sess.execute("interface tunnel %s ipsec preshared-key %s" % (name, ipsec_preshared_key))
            # sess.execute("interface tunnel %s ipsec enable" % name)
            # sess.execute("interface tunnel %s admin up" % name)
            name = 'a2b' if i == 0 else 'b2a'
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec preshared-key %s" % (name, ipsec_preshared_key))
            sess.execute("interface tunnel %s ipsec enable" % name)
            sess.execute("interface tunnel %s admin up" % name)
            time.sleep(10)
        time.sleep(30)

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in [self.spsessions[2], self.spsessions[3]]:
            for i in range(30):
                response = getTunnelInfo(sess)
                if 'Up - ' in response['Oper'].strip():
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def restoreInterfaces(self, sp=2):
            self.step.genStep('Restore interfaces')
            list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(0, 3))))
            # We need to remove rtr_lan0/rtr_wan0/rtr_lan1/rtr_wan1 on some lower VXOA Branches;
            list(map(lambda y: self.spsessions[sp].execute('no system router rtr_%s' % y), ['wan0', 'wan1', 'lan0', 'lan1']))
            #self.spsessions[sp].execute('write memory')
            sp_db_init = self.sps[sp]['init_script'].split('\r\n')
            #cmds = filter(lambda x: 'system router' in x or 'label' in x, sp_db_init)
            cmds = [x for x in sp_db_init if 'system router' in x]
            list(map(lambda x: self.spsessions[sp].execute(x), cmds))
            cmds = [x for x in sp_db_init if 'wccp' in x or 'vrrp' in x]
            list(map(lambda x: self.spsessions[sp].execute(x), cmds))
            #self.spsessions[sp].execute('write memory')
            logging.info("Waiting for 30 seconds")
            time.sleep(30)

    def tearDown_Case(self):
        self.deletePassthroughTunnel()

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            # self.__enableLocalSubnets('disable')
            self.upInterface()
            #self.restoreInterfaces()
            clearAllTgInfos(self.tgs_info)
            self.step.genStep("SSH logout VMWare ESXi.")
            ret = self.vmware_sess.execute("uname -a")
            self.step.genInfo("Teardown, os3vsp: %s" % ret)
            self.vmware_sess.close()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
