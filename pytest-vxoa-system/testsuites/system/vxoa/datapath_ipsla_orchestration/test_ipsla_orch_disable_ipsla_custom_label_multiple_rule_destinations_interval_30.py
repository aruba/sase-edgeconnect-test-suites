import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_orch,
    pytest.mark.test_ipsla_orch_disable_ipsla_custom_label_multiple_rule_destinations_interval_30
]
class TestIpslaOrchDisableIPSLACustomLabelMultipleIPDestinationsInterval30(TestCase):
    """
    VXOA-31132: Uncheck Enable IPSLA rule orchestration; use custom labels, configure label as hitachi_Internet,
    select custom label for internet breakout and add rule with multiple IPSLA rule destinations on appliance and
    keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec
    author: lyang
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.destination = lab_credentials.get('ipsla_host') + ",www.gmail.com"
        self.monitor_interface = "hitachi_Internet"
        self.new_Label = {
            "wan": {"1": {"name": "MPLS", "active": True}, "2": {"name": "Internet", "active": True},
                    "3": {"name": "LTE", "active": True}, "6": {"name": self.monitor_interface, "active": True}},
            "lan": {"4": {"name": "Voice", "active": True}, "5": {"name": "Data", "active": True}}
        }
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][5]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][3]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.oper_status = 'Up'

    def before(self):
        self.addNewLabel()
        # Verify new lable added and applied to appliances
        assert_true(self.verifyAddedLables())
        self.setLabelToAppliances()

    def verifyAddedLables(self):
        self.step.genStep("Verify that new lable synchronized to appliance")
        for i in range(30):
            deployment = applianceGet(RestURL.DEPLOYMENT)
            labels = self.parseLabels(deployment)
            if self.monitor_interface in list(labels.values()):
                return True
            else:
                time.sleep(3)
        return False

    def parseLabels(self, rest):
        results = {'': 'None'}
        for label in rest['sysConfig']['ifLabels']['lan']:
            results[label['id']] = label['name']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results[label['id']] = label['name']
        self.step.genInfo('lables: %s' % results)
        return results

    def setLabelToAppliances(self):
        self.step.genStep('Use custom labels to appliances.')
        wan_labels = self.gmsrest.getWANLabels()
        list(map(lambda x: x.execute('interface wan0 label %s' % wan_labels[self.monitor_interface]), self.spsessions))
        time.sleep(30)

        self.step.genStep('Reset wan0 ...')
        self.spsessions[0].execute('system router rtr3 ip %s label 6' % self.spa_wan0)
        self.spsessions[1].execute('system router rtr3 ip %s label 6' % self.spb_wan0)
        time.sleep(10)

    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tgb = self.tgs_info[1]  # Traffic Generator B
        self.gmsrest = GmsRest()

        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # wanem1
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']

        self.def_ipsla = {"destination": self.drive_data['def_ipsla'][0],
                          "keepAliveInterval": self.drive_data['def_ipsla'][1],
                          "upThreshold": self.drive_data['def_ipsla'][2],
                          "downThreshold": self.drive_data['def_ipsla'][3],
                          "enableIpslaRuleOrchestration": False,
                          "interval": self.drive_data['def_ipsla'][4]}

        self.oper_status = 'Up'

        self.def_Label = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.step.genInfo(self.def_Label)
        self.new_Label = None

        self.init()
        self.deleteIPSLARule()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

    def systemVxoaIPSLAOrchTemp(self):
        self.before()
        self.overlaysSetupAndApply()
        self.checkDisabledIPSLAState()
        self.configIPSLAForPing()
        self.shutdownInterface()
        self.checkIPSLAStateDown()
        self.checkDownResults()
        self.upInterface()
        self.checkIPSLAStateUp()
        self.checkUpResults()
        self.after()

    def checkDisabledIPSLAState(self, loop=30):
        sess = self.spsessions[0]

        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            response = sess.execute("show ip-tracking manager")
            temp = re.findall(r'on Port(.*)label', response)
            temp2 = re.findall(r'Oper Status: (.*).*', response)

            if len(temp) > 0 or len(temp2) > 0:
                assert_true(False, "Status is not matched over 30 times.")
            else:
                time.sleep(2)

        self.step.genStep("No IP SLA rule found as expected.")

    def addNewLabel(self):
        self.step.genStep('Add a new Label on orchestration.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.new_Label)

    def delNewLabel(self):
        self.step.genStep('Delete the new Label on orchestration.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.def_Label)

    def overlaysSetupAndApply(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, "useBackupOnBrownout": False,
                "wanPorts": {"primary": [wan_labels[self.monitor_interface]],"backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {"primary": [wan_labels[self.monitor_interface]],
                                                     "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}}

        self.ol_id = self.gmsrest.addOverlay(data)

        self.step.genStep('Setting IP SLA Rule on orchestration ...')
        gms_overlay_mgr_properties = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        gms_overlay_mgr_properties['enableIpslaRuleOrchestration'] = False
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, gms_overlay_mgr_properties)
        self.step.genInfo(gms_overlay_mgr_properties)

        new_ipsla = {"destination": self.destination,
                     "keepAliveInterval": self.drive_data['def_ipsla'][1],
                     "upThreshold": self.drive_data['def_ipsla'][2],
                     "downThreshold": self.drive_data['def_ipsla'][3],
                     "enableIpslaRuleOrchestration":False,
                     "interval": self.interval}
        postGmsRestSession(GmsRestURL.GMS_IPSLA, new_ipsla)
        self.step.genStep('Apply the overlay.')
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2)/pasthrough(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3, passthroughinclude=False)
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)

    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("0.0.0.0")
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count == max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def configIPSLAForPing(self):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        sess = self.spsessions[0]

        if self.monitor_port == 'wan0' or self.monitor_label == 'MPLS':
            self.ip_monitor_ip = self.destination
            self.monitor_label_port = self.drive_data['monitor_label'][1]
            self.monitor_label_interface = self.drive_data['monitor_label'][2]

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
                passthrough_name = self.getPassthroughTunnleName()
                sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.dn_action, self.attributes_type,passthrough_name))
                self.attributes_type = self.drive_data['attributes_type'][5]
                sess.execute('ip-tracking action %s attributes type=%s;tun-alias=%s' % (self.up_action, self.attributes_type,passthrough_name))

        sess.execute('ip-tracking manager %s attributes operation=%s;up-action=%s;dn-action=%s;interval=%s' % (self.mgr_ip_monitor, self.opr_ip_monitor, self.up_action, self.dn_action, self.interval))
        if self.monitor_port:
            sess.execute('ip-tracking operation %s attributes type=%s;ip-monitor-ip=%s;ka=1;up-thresh=1;dn-thresh=30;port-name=%s' % (self.opr_ip_monitor, self.monitor_type, self.ip_monitor_ip, self.monitor_port))
        else:
            sess.execute('ip-tracking operation %s attributes type=%s;ip-monitor-ip=%s;ka=1;up-thresh=1;dn-thresh=30;port-label=%s' % (self.opr_ip_monitor, self.monitor_type, self.ip_monitor_ip, self.monitor_label_port))

    def getPassthroughTunnleName(self):
        #Passthrough_MPLS_hgRxaerp
        name = "Passthrough_%s_%s" % (self.monitor_interface, self.ol)
        return name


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

    def shutdownInterface(self):
        if self.monitor_type == 'port-monitor':
            self.shutdownInterfaceForPort()
        elif self.monitor_type == 'ping-monitor':
            self.shutdownInterfaceForPing()
        else:
            self.shutdownInterfaceForVRRP()

        time.sleep(10)
    def shutdownInterfaceForPort(self):
        sess = self.spsessions[0]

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
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down ")
                return
            else:
                time.sleep(2)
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
        sess = self.spsessions[0]

        self.step.genStep('Up interface')
        applianceCliToShell(sess)
        if self.monitor_port:
            sess.execute('ip link set dev %s up' % self.monitor_port)
        else:
            sess.execute('ip link set dev %s up' % self.monitor_label_interface)
        applianceShellToCli(sess)
        self.__restoreInterfaces(0)

    def __restoreInterfaces(self,i):
        sess = self.spsessions[i]
        cmds = [x for x in self.sps[i]['init_script'].split('\r\n') if 'system router' in x or "vrrp" in x]
        list(map(lambda x: sess.execute('no system router rtr%s' % x), list(range(1,5))))
        list(map(lambda x: sess.execute(x), cmds))
        sess.execute('write memory')
        time.sleep(30)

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

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_IPSLA, self.def_ipsla)
            self.after()

            self.__restoreInterfaces(0)
            """
            Reboot appliance after enable dhcp for wan0 on spa
            Modified by Larry Yang on 2017-12-26
            """
            self.reboot()
            self.spsessions[0] = ApplianceSession(self.sps[0])
            self.__restoreInterfaces(1)
            self.reboot()
            self.spsessions[1] = ApplianceSession(self.sps[1])
            self.step.genStep("Restore tunnel on appliances.")
            resetTunnel()
            self.delNewLabel()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def test_ipsla_orch_disable_ipsla_custom_label_multiple_rule_destinations_interval_30(self):
        self.systemVxoaIPSLAOrchTemp()
