import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.CFD_TE783,
    pytest.mark.test_aa_link_integrity_test_cfd_TE783_set_up
]
class TestLinkIntegrityTestCFDTE783SetUp(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """
    Jira ID: VXOA-60390
    CFD automation, TE-783
    Setup for link integrity test cases.
    author:Daneswari
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.gms_host = GmsTestGlobals.getGMSHost()

        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()

        self.org_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)

    def addLabel(self, lan_label=None, wan_label=None, config=True):
        if config:
            data = self.org_labels
            if lan_label:
                data["lan"].update(lan_label)
            elif wan_label:
                data["wan"].update(wan_label)
            self.step.genInfo(data)
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        else:
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.org_labels)

    def test_aa_link_integrity_test_cfd_TE783_set_up(self):
        self.step.genInfo("Configure label on GMS")
        self.addLabel(wan_label={"9": {"name": "INET3", "active": True}})
        time.sleep(3)
        self.step.genInfo("Configure label on appliance")
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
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
        self.config_overlay()
        time.sleep(180)