import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_validation
]
class TestSWUpgradeValidation(unittest.TestCase):
    """
    Verify the appliance can not be upgraded by using invalid image file.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_SWUpgradeValidation(self):
        self.up = Upgrade()
        img_name = 'image-0.0.0.0_51155.img'
        
        self.step.genStep("Create an invalid image file({})".format(img_name))
        sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        sel_session.execute(self.drive_data['touch_img'][0] % img_name)
        self.step.genStep("Switch to '{}' view and upload the invalid image file.".format(self.up.el['button def_local_file']))
        self.up.be.button(ui_name=self.up.el['button def_local_file']).click(1)
        self.up.be.uploadfile(ui_name=self.up.el['button def_upload_image']).set('/tmp/{}'.format(img_name))
        self.up.be.wait(90).until(self.up.be.ec.visibility_of_element_located(self.up.be.icon(attr=self.up.el['icon upload_success'],comment='Upload success').xpath))
        assert_true(self.up.be.text(ui_name=img_name, section=self.up.be.icon(attr=self.up.el['icon upload_success'],comment='Upload success').xpath).is_displayed())
        sel_session.execute(self.drive_data['rm_cmd'][0])
        sel_session.close()
        self.up.be.radiobutton(ui_name=self.up.el['radiobutton install_only'], axes='preceding-sibling', ignore_hidden=True).set()
        self.step.genStep("Click '{}' button and verify the error message is displayed.".format(self.up.el['button def_install']))
        self.up.be.button(ui_name=self.up.el['button def_install']).click(3)
        assert_true(self.up.be.text(ui_name=self.up.el['text fail_to_upgrade']).is_displayed(), 
                        'Error message: {} is not displayed.'.format(self.up.el['text fail_to_upgrade']))
        self.step.genStep("Switch to '{}' view and enter an invalid image URL.".format(self.up.el['button def_url']))
        self.up.be.button(ui_name=self.up.el['button def_url']).click(1)
        url = self.drive_data['image_url'][0] + '0.0.0.0_51155.img'
        self.up.be.inputbox(ui_name=self.up.el['inputbox image_url']).set(url)
        self.step.genStep("Click '{}' button and verify the error message is displayed.".format(self.up.el['button def_install']))
        self.up.be.button(ui_name=self.up.el['button def_install']).click(3)
        self.up.be.button(ui_name=self.up.el['button upgrade_reboot'], section=self.up.el['section confirm_upgrade_reboot']).click(1)
        assert_true(self.up.be.text(ui_name=self.up.el['text img_is_not_found']).is_displayed())
        hostname = genRandomChar("alphabet", 8)
        url = 'http://{}/{}'.format(hostname, img_name)
        self.up.be.inputbox(ui_name=self.up.el['inputbox image_url']).set(url)
        self.step.genStep("Click '{}' button and verify the error message is displayed.".format(self.up.el['button def_install']))
        self.up.be.button(ui_name=self.up.el['button def_install']).click(3)
        self.up.be.button(ui_name=self.up.el['button upgrade_reboot'], section=self.up.el['section confirm_upgrade_reboot']).click(1)
        assert_true(self.up.be.text(ui_name=self.up.el['text invalid_host'] % hostname).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
