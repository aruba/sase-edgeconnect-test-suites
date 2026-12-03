import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcerts,
    pytest.mark.test_sslcerts_add_del_pem
]
class TestSslCertsAddDelPem(unittest.TestCase):
    """
    Verify user can add and delete PEM certificate files
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_SslCertsAddDelPem(self):
        ssl = SslCerts()
        ssl.tb.delete()
        expect_issuedto = []
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add certificate file %s' % name)
            ssl.be.button(ui_name=ssl.el['button def_add']).click()
            ssl.be.uploadfile(ui_name=ssl.el['uploadfile cert'], section=ssl.el['section add_cert']).set(ssl.path + name + '.pem')
            ssl.be.uploadfile(ui_name=ssl.el['uploadfile key'], section=ssl.el['section add_cert']).set(ssl.path + name + '.key')
            if 'none' not in name:
                 ssl.be.inputbox(ui_name=ssl.el['inputbox passphrase'], section=ssl.el['section add_cert']).set(self.drive_data['passphrase'])
            ssl.be.button(ui_name=ssl.el['button dialog_add'], section=ssl.el['section add_cert']).click(1)
            ssl.waitWaitingDialogInvisiable()
            expect_issuedto.append([name])
        
        self.step.genStep('Click Apply button and verify data')
        ssl.be.button(ui_name=ssl.el['button def_apply']).click(2)
        ssl.waitWaitingDialogInvisiable()
        msg_bar = ssl.be.icon(attr=ssl.be.el['common_element']['icon global_msg'], comment="Global Message")
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, ssl.el['text apply_success_msg'])
        actual_issuedto = ssl.tb.data(columns=[ssl.el['table hdr_issuedto']])
        self.step.genInfo('Expect_issuedto: %s Actual_issuedto: %s' % (expect_issuedto, actual_issuedto))
        assert_true(assertRecordsEqual(expect_issuedto, actual_issuedto))
        rest_table1 = ssl.parseSslCertsRest()
        webu_table1 = ssl.tb.data(columns=[ssl.el['table hdr_issuer'],ssl.el['table hdr_issuedto'],ssl.el['table hdr_date']])
        self.step.genInfo('Rest: %s WebUI: %s' % (rest_table1, webu_table1))
        assert_true(assertRecordsEqual(rest_table1, webu_table1))
        
        self.step.genStep('Delete all certificate files and verify data')
        ssl.tb.delete()
        ssl.be.button(ui_name=ssl.el['button def_apply']).click(1)
        ssl.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, ssl.el['text apply_success_msg'])
        rest_table2 = ssl.parseSslCertsRest()
        webu_table2 = ssl.tb.data(columns=[ssl.el['table hdr_issuer'],ssl.el['table hdr_issuedto'],ssl.el['table hdr_date']])
        self.step.genInfo('Rest: %s WebUI: %s' % (rest_table2, webu_table2))
        assert_true(assertRecordsEqual(rest_table2, webu_table2))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
