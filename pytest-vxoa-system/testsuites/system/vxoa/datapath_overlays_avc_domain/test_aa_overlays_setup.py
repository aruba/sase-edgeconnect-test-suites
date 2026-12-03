import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.datapath_overlays_avc_domain_setup
]
class TestOverlaysSetup(DhcpHelpers, TestCase):
    """
    Configure dual bridge mode and interface labels for overlays
    author: jli
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond8193 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0358')))

    def test_OverlaysSetup(self):
        if self.beyond8193:
            self.__enforceOverlay('false')

        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        gmsrest = GmsRest()
        wan_labels = gmsrest.getWANLabels()
        lan_labels = gmsrest.getLANLabels()
        gmsrest.pushLabels()
        sys_mode = getSystemMode(self.spsessions[0])

        if sys_mode == 'router-inline':
            self.step.genStep('Configure interface labels')
            self.restoreInterfaces(self.spsessions, self.sps)
        elif sys_mode == 'bridge':
            self.step.genStep('Configure dual bridge mode')
            tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
            second_ips = [[tb_para['SP3_APPIP'].strip(), '24', tb_para['WANEM_DPIP3'].strip()],
                          [tb_para['SP4_APPIP'].strip(), '24', tb_para['WANEM_DPIP4'].strip()]]

            for sp, second_ip in zip(self.sps, second_ips):
                spsession = ApplianceSession(sp)
                setSystemMode(spsession, 'bridge', second_ip)
                spsession.close()
            self.step.genStep('Configure interface labels')
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: x.execute('interface lan0 label %s' % lan_labels[self.drive_data['lan_labels'][0]]),
                self.spsessions))
            list(map(lambda x: x.execute('interface lan1 label %s' % lan_labels[self.drive_data['lan_labels'][1]]),
                self.spsessions))
            list(map(lambda x: x.execute('interface wan0 label %s' % wan_labels[self.drive_data['wan_labels'][0]]),
                self.spsessions))
            list(map(lambda x: x.execute('interface wan1 label %s' % wan_labels[self.drive_data['wan_labels'][1]]),
                self.spsessions))
            self.step.genStep('Configure interface outbound max bandwidth')
            if_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
            list(map(lambda x: x.execute('system mode bridge bvi0 outbound-max-bw %s' % if_bw), self.spsessions))
            list(map(lambda x: x.execute('system mode bridge bvi1 outbound-max-bw %s' % if_bw), self.spsessions))
        else:
            pass

        self.step.genStep("Enable option 'Automatically include local subnets'.")
        self.__enableLocalSubnets()

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def __enforceOverlay(self, status='false'):
        self.step.genStep("Enforce overlay(maintain end-to-end mapping): %s" % status)
        enforce_overlay = {"enforce_overlay": '%s' % status}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, enforce_overlay, x), self.indexes))

    def tearDown(self):
        list(map(lambda x: x.execute('write memory'), self.spsessions))
        list(map(lambda x: x.close(), self.spsessions))
