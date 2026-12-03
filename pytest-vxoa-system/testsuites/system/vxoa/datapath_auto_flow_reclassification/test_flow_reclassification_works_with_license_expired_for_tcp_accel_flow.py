import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_license_expired_for_tcp_accel_flow,
    pytest.mark.skip(reason="NA for VX applaince")
]
class TestFlowReclassificationWorksWithLicenseExpiredForTcpAccelFlow(FlowsHelpers,TestCase):
    """
    VXOA-28428: Vaild license - flow is going through, license expired verify TCP accelerated flows get reset.
    author: yye
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][0]
        self.port = self.drive_data['port']
        self.expiredlicenseKey = self.drive_data['licenseKey'][0]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))
        self.configSubnetSharing()
        deleteRoutePolicies(self.spsessions[0])

    def configSubnetSharing(self, status='enable'):
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def sendTraffic(self):
        self.step.genInfo('Aborting Traffic:')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowsCount(expected=0,loops=35,ports=self.port))
        self.step.genStep('Generate Traffic:')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.port, protocol=self.protocol)

    def verifyFlowsBeforeReclassfication(self):
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))

    def updateLicense(self):
        json_data={'licenseKey': self.expiredlicenseKey}
        self.step.genInfo("json_data is %s" % json_data)
        rest_lic = appliancePost(RestURL.LICENSE, json_data)
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        list(map(lambda x: x.close(), self.spsessions))
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def verifyFlowsReclassficationWorks(self,loop=10):
        for i in range(loop):
            self.step.genInfo('Verify flows count is 0')
            assert_true(self.verifyFlowsCount(expected=0, ports=self.port))
            self.step.genInfo("Sleep 10 seconds.")
            time.sleep(10)

    def test_FlowReclassificationWorksWithLicenseExpiredForTcpAccelFlow(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. There are tunnels active between SPA and SPB.(e.g.gms_SEL4-VX1000A_SEL4-VX1000B)
        Steps:
        1. Generate TCP accelerated traffic Flow: tga->tgb
        2. Verify the flow is on the tunnel(e.g. 'gms_SEL4-VX1000A_SEL4-VX1000B') and the count is '1'
        3. Update the license(Rest API) to the expired one and reboot the appliance:
            oMOj-D2QG-JlVX-1wrw-j0AX-6WpK-3xFp-x9pT-nH0p-AIDO-Rinf-2/uZ-U9cu-xhOj-pOKR-1Zkj-CnWf-uXNX-VvxT-KCHp-yunH-XA==
        4. Verify the flow get reset:so the flow count will be '0'
        """
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        if self.tb_para['testbed_type'] == 'hardware':
            self.step.genInfo("Testcase has been skipped in HW Setup")
        else:

            self.sendTraffic()

            self.step.genStep('Check the flow is on tunnel and the number of flow is 1')
            self.verifyFlowsBeforeReclassfication()

            self.step.genStep('Update the license to the expired one and reboot the appliance')
            self.updateLicense()

            self.verifyFlowsReclassficationWorks()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            #for num, sess in enumerate(self.spsessions):
            #    self.step.genStep("Restore 'Automatically include local subnets' to disable as default setting.")
            #    configLocalSubnetsSharing(sess, status='disable')
            self.step.genInfo('Restore license.')
            self.cmd = [x for x in self.sps[0]['init_script'].split('\r\n') if 'license install' in x][0]
            self.spsessions[0].execute(self.cmd)
            self.step.genStep("Reboot appliance.")
            self.spsessions[0].execute("write memory")
            self.spsessions[0].execute("reboot")
            assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
            self.step.genInfo("Sleep 90 seconds.")
            time.sleep(90)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)