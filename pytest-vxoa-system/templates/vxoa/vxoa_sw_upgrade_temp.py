from api.common.apmgm_dependency import *

class VxoaSWUpgradeTemp(object):
    """
    Steps of this template:
    1. Select 'URL'/'Local File' view and input the Image File URL/upload the image.
    2. Select 'Install Only'/'Install and set next boot partition'/'Install and Reboot' option and click Install button.
    3. Wait for the install process completed.
    4. Verify the image is installed.
    5. Switch to the current testing version.
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.view = None
        self.upgrade_type = None
    
    def switch_partition(self):
        pass
    
    def verify(self):
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.up = Upgrade()
        self.init()

    def vxoaSWUpgradeTemp(self):
        self.tb_header = self.up.tb.header
        time.sleep(5)
        self.orig_data = {'tb_data': self.up.tb.data()}
        self.orig_data['active_id'] = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table active'])] == 'yes'][0][0]
        self.orig_data['non_active'] = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table active'])] == 'no'][0]
        self.orig_data['next_boot_id'] = [x for x in self.orig_data['tb_data'] if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0]
        
        self.switch_partition()
        
        self.up.be.button(ui_name=self.view).click(1)
        self.step.genStep("Get image from server.")
        new_ver = self.up.get_image(remote_host=self.drive_data["image_server"][0],
                                    username=self.drive_data["image_server"][1],
                                    passwd=self.drive_data["image_server"][2],
                                    excluded_ver=self.orig_data['non_active'][3],
                                    req_scp=True if self.view != self.up.el['button def_url'] else False)
        self.step.genInfo("Version '{}' will be installed.".format(new_ver))
        
        if self.view == self.up.el['button def_url']:
            self.step.genStep("Switch to '{}' view and enter the image URL.".format(self.view))
            image_url = self.drive_data['image_url'][0] + new_ver
            self.up.be.inputbox(ui_name=self.up.el['inputbox image_url']).set(image_url)
        else:
            self.step.genStep("Switch to '{}' view and upload image.".format(self.view))
            image_url = '/tmp/{}'.format(new_ver)
            self.up.be.uploadfile(ui_name=self.up.el['button def_upload_image']).set(image_url)
            self.up.be.wait(90).until(self.up.be.ec.visibility_of_element_located(self.up.be.icon(attr=self.up.el['icon upload_success'],comment='Upload success').xpath))
            assert_true(self.up.be.text(ui_name=new_ver, section=self.up.be.icon(attr=self.up.el['icon upload_success'],comment='Upload success').xpath).is_displayed())
            
            sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
            sel_session.execute(self.drive_data['rm_cmd'][0])
            sel_session.close()
            
        self.step.genStep("Select '{}' option.".format(self.upgrade_type))
        self.up.be.radiobutton(ui_name=self.upgrade_type, axes='preceding-sibling', ignore_hidden=True).set()
        self.up.be.button(ui_name=self.up.el['button def_install']).click(1)
        if self.upgrade_type == self.up.el['radiobutton install_reboot']:
            self.up.be.button(ui_name=self.up.el['button upgrade_reboot'], section=self.up.el['section confirm_upgrade_reboot']).click(5)
        
        self.step.genStep("Verify the progress bar is display.")
        assert_true(self.up.be.icon(attr=self.up.el['icon progress_bar'],comment='Progress Bar').is_displayed())
        self.up.be.wait(180).until(self.up.be.ec.invisibility_of_element_located(self.up.be.icon(attr=self.up.el['icon progress_bar'],comment='Progress Bar').xpath))
        time.sleep(1)
        
        if self.upgrade_type != self.up.el['radiobutton install_reboot']:
            assert_true(self.up.be.text(ui_name=self.successful_msg).is_displayed())
            self.cur_tb = self.up.tb.data()
            self.step.genStep("Verify the new version({}) is install to the non-active partition.".format(new_ver))
            assert_true([x for x in self.cur_tb if x[self.tb_header.index(self.up.el['table active'])] == 'no'][0][3] in new_ver)
        else:
            time.sleep(180)
            assert_true(Login().login())
            self.up.menu.select()
            cur_tb = self.up.tb.data()
            self.step.genStep("Verify that both active and next boot partition id are {}".format(self.orig_data['non_active'][0]))
            assert_equal(self.orig_data['non_active'][0], [x for x in cur_tb if x[self.tb_header.index(self.up.el['table active'])] == 'yes'][0][0])
            assert_equal(self.orig_data['non_active'][0], [x for x in cur_tb if x[self.tb_header.index(self.up.el['table next_boot'])] == 'yes'][0][0])
            
            self.step.genStep("Verify the active partition version in table is correct.")
            cur_ver = [x for x in cur_tb if x[self.tb_header.index(self.up.el['table active'])] == 'yes'][0][3]
            self.step.genInfo("The active partition version: {}".format(cur_ver))
            assert_true(cur_ver in new_ver)
            
            self.step.genStep("Verify the version in the top right corner is correct.")
            assert_true(self.up.be.text(ui_name=cur_ver, 
                                        section=self.up.be.icon(attr=self.up.be.el['vxoa_common_element']['icon site_header'],comment='site header').xpath).is_displayed())
        self.verify()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals().getAppliance())
            spsession.execute("boot system {}".format(self.orig_data['active_id']))
            if self.upgrade_type == self.up.el['radiobutton install_reboot']:
                rebootApp(spsession)
                time.sleep(30)
            spsession.close()
