import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.datapath_sanity_ftw,
    pytest.mark.TestFTWPowerOnOffPhysicalAppliace
]
class TestFTWPowerOnOffPhysicalAppliace(FlowsCli, TestCase):
    """
    vxoa-3545:FTW - power off/on appliance
    Preconditions:
    pvx100systest1 nx1700c: physical appliance in bridge mode, with one tg connected to appliance lan side
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp_name = ['spa', 'spc']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tg_name = ['tga', 'tgb', 'tgc']
        self.tgs = createAllTgInfos()
        for i, tg in enumerate(self.tgs):
            self.step.genInfo("%s: %s" % (self.tg_name[i], tg))
        self.flowscli = FlowsCli()
        self.other_app = 'yes'
        # Overlay
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def __verifyFlows(self, spsession, expected):
        ret = self.flowscli.verifyFlowsCount(spsession=spsession,
                                             expected=expected,
                                             ports=['0'],
                                             src_ip=self.tgs[2]['datapath_ip'],
                                             dst_ip=self.tgs[0]['datapath_ip']
                                             )
        self.step.genInfo('Matched flows: %s' % self.flowscli.flows)
        assert_true(ret)

    def test_FTWPowerOnOffPhysicalAppliace(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Remove all exist Route Policies on %s." % self.sp_name[num])
            deleteRoutePolicies(sess)

            self.step.genStep("Remove all exist Qos Policies on %s." % self.sp_name[num])
            deleteQoSPolicies(sess)

            self.step.genStep("Remove all exist Opt Policies on %s." % self.sp_name[num])
            deleteOptPolicies(sess)

            self.step.genStep("Remove all exist Tunnels on %s." % self.sp_name[num])
            deleteTunnel([sess])

            self.step.genStep("Enable 'Automatically establish tunnels' and 'Use shared subnet information'")
            sess.execute("system auto-tunnel enable")
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')

            self.step.genStep("Use the system network-memory command to erase system network memory.")
            sess.execute("system network-memory erase")
            time.sleep(5)

        self.step.genStep("Enable Bypass on Appliance c by default.")
        self.spsessions[1].execute("system bypass enable")
        self.step.genStep("Sleep 15 seconds to wait bypass take effect.")
        time.sleep(15)

        self.step.genStep('Send traffic from tgc to tga with ping')
        pingAbort(self.tgs[2])
        pingAbort(self.tgs[0])
        time.sleep(5)
        pinging(self.tgs[2], self.tgs[0])

        self.step.genStep("Sleep 20 seconds.")
        time.sleep(20)

        self.step.genStep("Check flows on appliance c")
        self.__verifyFlows(self.spsessions[1], 0)
        self.step.genStep("Check flows on appliance a")
        self.__verifyFlows(self.spsessions[0], 1)

        self.step.genStep("Reboot appliance c")
        self.spsessions[1].execute("write memory")
        self.spsessions[1].execute("reboot")

        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

        self.step.genStep("Check flows on appliance a after reboot appliance c")
        self.__verifyFlows(self.spsessions[0], 1)

        session.waitForAppliancesToReboot([self.spsessions[1]])
        self.spsessions[1].close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        self.spsessions[1] = ApplianceSession(self.sps[1])

        self.step.genStep("Check flows on appliance c after reboot appliance c")
        self.__verifyFlows(self.spsessions[1], 0)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            pingAbort(self.tgs[2])
            pingAbort(self.tgs[0])
            time.sleep(5)
            clearAllTgInfos(self.tgs)
            self.spsessions[1].execute("system bypass disable")
            resetTunnel(self.spsessions, self.sps)
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)