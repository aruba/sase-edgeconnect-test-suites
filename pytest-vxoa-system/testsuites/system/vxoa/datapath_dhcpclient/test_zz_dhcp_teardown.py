import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.datapath_dhcpclient_teardown
]
class TestDhcpClientTeardown(TestCase):
    """
    vxoa-3201:Tear down: Clear configuration dhcp client for appliances
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.gmsrest = GmsRest()
        self.wanemsession0 = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def test_DhcpClientTeardown(self):
        self.step.genStep("Remove the applied overlay.")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Disable option 'Automatically include local subnets' on both appliances.")
        #map(lambda x: x.execute('system auto-subnet add-local-lan disable'), self.spsessions)
        #map(lambda x: x.execute('system auto-subnet add-local-wan disable'), self.spsessions)
        # self.__enableLocalSubnets('disable')

        self.step.genStep("Stop service dhcpd on wanem and wanem2.")
        self.wanemsession0.execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
        self.wanemsession0.execute("service dhcpd stop")
        self.wanemsession1.execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
        self.wanemsession1.execute("service dhcpd stop")

    def tearDown(self):
        try:
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            self.step.genInfo(self.wanemsession0.execute("service dhcpd status"))
            self.step.genInfo(self.wanemsession1.execute("service dhcpd status"))
            closeWanemCliSession(self.wanemsession0)
            closeWanemCliSession(self.wanemsession1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
