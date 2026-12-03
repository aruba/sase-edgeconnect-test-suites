import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.test_aa_best_internet_link_set_up
]
class TestBestINETBreakoutLinkSetup(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Setup for Best internet breakout link cases.

    author:zdai
    """

    def init(self):
        self.org_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_name = ['tga', 'tgb']
        self.tgs_info = createSpecificTgInfos(self.tgs_name, 'full')
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.tga_eth1 = self.tb_para['tga-eth1']
        self.tgb_eth1 = self.tb_para['tgb-eth1']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1), createWanemCliSession(2)]
        self.gmsrest = GmsRest()
        self.gms_host = GmsTestGlobals.getGMSHost()

        # self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.spa_current_version = self.getCurrentVersion(self.spsessions[0])
        self.spb_current_version = self.getCurrentVersion(self.spsessions[1])

        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))

        self.orig_version_gms = GmsTestGlobals.getGMSVersion()
        assert_true(compareVersion(self.orig_version_gms, "8.10.0"))
        self.init()

    def addLabel(self, lan_label=None, wan_label=None, config=True):
        if config:
            data = self.org_labels
            if lan_label:
                data["lan"].update(lan_label)
            elif wan_label:
                data["wan"].update(wan_label)
            self.step.genInfo(data)
            # assert_true(lan_label)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        else:
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.org_labels)

    def Config_SP_label(self, spn, rtrnum, ipa, labelname):
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. ")
        response_tmp = self.spsessions[spn].execute("system router %s ip %s label %s" % (rtrnum, ipa, labelname))

        loop_time = 0
        while 'not a valid label' in response_tmp:
            if loop_time == 0:
                self.connectGms(spn)
                time.sleep(20)
            time.sleep(5)
            loop_time = loop_time + 1
            response_tmp = self.spsessions[spn].execute("system router %s ip %s label %s" % (rtrnum, ipa, labelname))
            if loop_time == 20:
                self.step.genInfo("Config wan0 label failed.")
                assert_false('not a valid label' in response_tmp)

    def test_aa_best_internet_link_set_up(self):
        self.step.genStep('GMS remove Apply Overlay')
        self.gmsrest.removeApplyOverlay()
        self.step.genStep('GMS remove Overlay')
        self.gmsrest.delOverlays()
        self.step.genInfo("Configure label on GMS")
        self.addLabel(wan_label={"9": {"name": "INET3", "active": True}})
        time.sleep(3)
        self.step.genInfo("Configure label on appliance")
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            # map(lambda x: sess.execute(x), cmds)
            for cmd in cmds:
                response_tmp = sess.execute(cmd)
                loop_time = 0
                while 'not a valid label' in response_tmp:
                    if loop_time == 0:
                        self.connectGms(num)
                        time.sleep(20)
                    time.sleep(5)
                    loop_time = loop_time + 1
                    response_tmp = sess.execute(cmd)
                    if loop_time == 20:
                        self.step.genInfo("Config wan0 label failed.")
                        assert_false('not a valid label' in response_tmp)
            sess.execute('write memory')

    def tearDown(self):
        pass