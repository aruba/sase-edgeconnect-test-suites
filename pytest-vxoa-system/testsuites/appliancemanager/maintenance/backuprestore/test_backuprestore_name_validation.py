import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrNameValidation
]
class Test_AppMaintBrNameValidation(unittest.TestCase):
    """
    Sel-643:Name validation for backup file.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_AppMaintBrNameValidation(self):
        br = BackupRestore()
        char_list = list('!"#$%&\'()*+,./:;<=>?@[\\]^`{|}~')
        spec_chars = random.choice(char_list) + random.choice(char_list)
        neg_names = [spec_chars, '.' + genRandomChar('alphabet', 1), genRandomChar('alphabet', 1) + '.', 
                    genRandomChar('alphabet', 257), '']
        right_name = genRandomChar('alphabet', 8)
        ipb_fn = br.be.inputbox(ui_name=br.el['inputbox file_name'])
        neg_msg = br.el['text file_name_err_msg1']
        for neg_name in neg_names:
            self.step.genStep('Input string "%s" as file name.' % neg_name)
            ipb_fn.set(neg_name + '\ue004')
            self.step.genStep('Verify error message "%s" is displayed.' % neg_msg)
            assert_true(br.be.text(ui_name=neg_msg).is_displayed())
            time.sleep(2)
            self.step.genStep('Input correct file name.')
            ipb_fn.set(right_name + '\ue004')
            self.step.genStep('Verify no error message is displayed.')
            time.sleep(1)
            assert_false(br.be.icon(attr=br.be.el['common_element']['icon global_msg']).is_displayed())
            
        same_name = random.choice([x[0] for x in br.tb.data()])
        self.step.genStep('Input string "%s" as file name.' % same_name)
        ipb_fn.set(same_name + '\ue004')
        self.step.genStep('Verify error message "%s" is displayed.' % br.el['text file_name_err_msg2'])
        btn_backup = br.be.button(ui_name=br.el['button def_backup'])
        btn_backup.click(0.5)
        assert_true(br.be.text(ui_name=br.el['text file_name_err_msg2']).is_displayed())
        time.sleep(2)
        
        middle_space = genRandomChar('alphabet', 2) + ' ' + genRandomChar('alphabet', 2)
        self.step.genStep('Input string "%s" as file name.' % middle_space)
        ipb_fn.set(middle_space + '\ue004')
        err_msg3 = (br.el['text file_name_err_msg3'] % (middle_space, middle_space))
        self.step.genStep('Verify error message "%s" is displayed.' % err_msg3)
        btn_backup.click(0.5)
        br.waitWaitingDialogInvisiable()
        assert_equal(br.be.icon(attr=br.be.el['common_element']['icon global_msg']).text, err_msg3)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
