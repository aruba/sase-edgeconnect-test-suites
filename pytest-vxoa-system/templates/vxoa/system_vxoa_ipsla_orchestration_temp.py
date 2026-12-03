from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import DhcpHelpers

class SystemVxoaIPSLAOrchTemp(FlowsHelpers, DhcpHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Add a new overlay and apply it to appliances
    2. Setting IP SLA Rule on orchestration
    3. Apply this overlay
    4. Verify overlay(count:1)/underlay(count:2)/pasthrough(count:2) tunnels are applied by overlay.
    5. IP SLA is added to appliance and status is Up.
    6. Shut down interface.
    7. IP SLA status is Down and IP SLA disable the passthrough tunnel.
    8. Up interface
    9. IP SLA status is Up and the passthrough tunnel resotre to up/active.
    author: jli
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.interval = None
        self.destination = None
        self.monitor_interface = None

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
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.restoreInterfaces(self.spsessions, self.sps)
        # wanem1
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']

        self.def_ipsla = {"destination": self.drive_data['def_ipsla'][0],
                          "keepAliveInterval": self.drive_data['def_ipsla'][1],
                          "upThreshold": self.drive_data['def_ipsla'][2],
                          "downThreshold": self.drive_data['def_ipsla'][3], "interval": self.drive_data['def_ipsla'][4]}

        self.oper_status = 'Up'

        self.def_Label = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.new_Label = None

        self.init()

    def systemVxoaIPSLAOrchTemp(self):
        self.before()
        self.overlaysSetupAndApply()
        self.checkIPSLAState()
        self.shutdownInterface()
        self.checkIPSLAState()
        self.checkTunnelDownResults()
        self.upInterface()
        self.checkIPSLAState()
        self.checkTunnelUpResults()


    def verifyAddedLables(self):
        self.step.genStep("Verify that new lable synchronized to appliance")
        for i in range(60):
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
        gms_overlay_mgr_properties['enableIpslaRuleOrchestration'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, gms_overlay_mgr_properties)
        new_ipsla = {"destination": self.destination,
                          "keepAliveInterval": self.drive_data['def_ipsla'][1],
                          "upThreshold": self.drive_data['def_ipsla'][2],
                          "downThreshold": self.drive_data['def_ipsla'][3], "interval": self.interval}
        postGmsRestSession(GmsRestURL.GMS_IPSLA, new_ipsla)

        self.step.genStep('Apply the overlay.')
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3, passthroughinclude=False)
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)

    def getPassthroughTunnleName(self):
        #Passthrough_MPLS_hgRxaerp
        name = "Passthrough_%s_%s" % (self.monitor_interface, self.ol)
        return name

    def shutdownInterface(self):
        self.step.genStep('Shut down interface on eth1 of wanem')
        interfaceDownCmd = 'ifdown eth1'
        self.step.genInfo(interfaceDownCmd)
        self.wanemsession.execute(interfaceDownCmd)

        self.oper_status = 'Down'
        self.step.genInfo('Wait 30 seconds.')
        time.sleep(30)

    def upInterface(self):
        self.step.genStep('Up interface on eth1 of wanem')
        interfaceUpCmd = 'ifup eth1'
        self.step.genInfo(interfaceUpCmd)
        self.wanemsession.execute(interfaceUpCmd)

        self.oper_status = 'Up'
        self.step.genInfo('Wait 30 seconds.')
        time.sleep(30)

    def checkIPSLAState(self, loop=30):
        sess = self.spsessions[0]

        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status' % i)
            response = sess.execute("show ip-tracking manager")
            temp = re.findall(r'on Port(.*).*', response)
            temp2 = re.findall(r'Oper Status: (.*).*', response)

            flag = 0
            for j in range(len(temp)):
                monitor_interface = temp[j].split()
                status = temp2[j].split()

                if monitor_interface[0] =='wan0' and status[0] == self.oper_status:
                    self.step.genStep("IP SLA status is %s" % status[0])
                    flag = 1
                    return
                else:
                    time.sleep(1)

            if flag == 1:
                return
            time.sleep(1)

        assert_true(False, "Status is not matched over 30 times.")

    def checkTunnelDownResults(self):
        sess = self.spsessions[0]
        passthrough_name = self.getPassthroughTunnleName()
        response = sess.execute("show tunnel %s" % passthrough_name)
        count = response.count("Down - IP SLA Disabled")
        count1 = response.count("Up - IP SLA Disabled")
        if count == 1 or count1 == 1:
            self.step.genStep("IP SLA disable the passThrough tunnel.")
        else:
            assert_true(False, 'Disable passThrough tunnel failed.')

    def checkTunnelUpResults(self):
        sess = self.spsessions[0]
        passthrough_name = self.getPassthroughTunnleName()
        response = sess.execute("show tunnel %s" % passthrough_name)
        count = response.count("Up - Active")
        if count == 1:
            self.step.genStep("passThrough Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable passThrough tunnel failed.')

    def addNewLabel(self):
        self.step.genStep('Add a new Label on orchestration.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.new_Label)

    def delNewLabel(self):
        self.step.genStep('Delete the new Label on orchestration.')
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.def_Label)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            postGmsRestSession(GmsRestURL.GMS_IPSLA, self.def_ipsla)
            self.after()

            self.restoreInterfaces(self.spsessions, self.sps)
            self.step.genStep("Restore tunnel on appliances.")
            resetTunnel()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)