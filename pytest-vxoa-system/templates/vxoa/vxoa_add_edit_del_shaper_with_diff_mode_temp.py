from api.common.apmgm_dependency import *
import random
class VxoaAddEditDelShaperWithDiffModeTemp(object):
    """
    Steps of this template:
    1. Set the appliance mode as specified mode.
    2. Open the 'Configuration - Shaper' page, and change some values of shaper table for WAN and apply.
    3. Click "Add Shaper" to add another interface and save settings.
        Verify the table title is same as the interface name
        Verify "Restore Defaults" link is hidden.
        Verify values of all the table are same as the interface WAN.
        Verify the UI data is consistent with Rest API.
    4. Change the name and other values of one entry in the new shaper and apply.
        Verify the name and values can be changed in the new shaper.
        Verify the UI data is consistent with Rest API.
    5. Switch to the WAN shaper.
        Verify the name is changed automatically.
        Verify the other values are not changed.
        Verify the UI data is consistent with Rest API.
    6. Repeat Step 3~5 to test another interface.
    7. Delete all shapers except the WAN shaper and save settings.
        Verify all shapers can be deleted except WAN shaper.
        Verify the UI data is consistent with Rest API.
    8. Restore the shaper WAN and set the appliance mode as 'Single Bridge' and disable 'Bonding'.
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.mode = None
        self.bd_sec = None
    
    def __switchSysMode(self):
        sys_mode = {"single_bridge_bonding":['bwan0'],"single_bridge_normal":['wan0'],
                    "dual_bridge_normal":['wan0','wan1'],"single_server_normal":['mgmt0'],
                    "single_router_bonding":['bwan0'],"single_router_normal":['wan0'],
                    "dual_router_bonding":['bwan0','blan0'],"dual_router_normal":['wan0','lan0']}
        bonding = {'bonding':'enable','normal':'disable'}
        mode_parse = self.mode.split('_')
        if len(sys_mode[self.mode]) > 1:
            network = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
            second_ip = [network + ".1","24",network + ".254"]
        else:
            second_ip = None
        spsession = ApplianceSession(ApMgmGlobals().getAppliance())
        assert_true(setSystemMode(spsession, mode_parse[1], second_ip,bonding[mode_parse[2]]))
        spsession.close()
        time.sleep(30)
        self.interface = sys_mode[self.mode]
    
    def __save(self, direction='outbound'):
        msg_bar = self.s.be.icon(attr=self.s.be.el['common_element']['icon global_msg'], comment="Global Message").loc
        btn_apply = self.s.be.button(ui_name=self.s.el['button apply']).click()
        self.s.waitWaitingDialogInvisiable(60)
        if direction == 'outbound':
            self.s.be.button(ui_name=self.s.el['button def_outbound']).click(0.5)
        else:
            self.s.be.button(ui_name=self.s.el['button def_inbound']).click(0.5)
            
    def __verifyUiData(self,shaper,exp_data,sec):
        self.step.genStep("Verify the '%s' shaper data is correct." % shaper)
        self.s.be.select(comment='Shaper List', section=sec).set(shaper)
        act_data = self.s.tb.data(columns=[self.s.el['table hdr_min_act'],self.s.el['table hdr_max_act'], self.s.el['table hdr_min_abs'],self.s.el['table hdr_max_abs']],included=False)
        self.step.genInfo("Expect data: {0}, Actual data: {1}.".format(exp_data,act_data))
        assert_true(exp_data in act_data)
        
    def __verifyRest(self,shaper, direction):
        self.step.genStep('Verify the UI data(%s) is consistent with Rest API.' % shaper)
        if shaper == self.def_ui_wan:
            tb_rst = getShaperByRestURL(direction=direction)['wan']['traffic-class']
        else:
            tb_rst = getShaperByRestURL(direction=direction)[shaper]['traffic-class']
        #self.s.be.select(comment='Shaper List').set(shaper)
        #self.ui_rep = self.s.tb.data()
        self.step.genInfo("'{0}' shaper UI report data: {1}, '{0}' shaper Rest data: {2}.".format(shaper,self.exp_ui_data[shaper], tb_rst))
        assert_equal(sorted(self.exp_ui_data[shaper]),sorted(tb_rst))
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init()
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.__switchSysMode()
        assert_true(Login().login())
        self.s = Shaper()
        spsession = session.Appliance(ApMgmGlobals().getAppliance())
        self.cmd_wan0 = 'no shaper inbound %s' % self.s.el['text interface_wan0']
        self.cmd_wan = 'no shaper inbound wan'
        spsession.execute(self.cmd_wan0)
        spsession.execute(self.cmd_wan)
        spsession.execute('write memory')
        spsession.close()
        self.s.menu.select()
        
    def vxoaAddEditDelShaperWithDiffModeTemp(self):
        inbd_sec = self.s.be.icon(attr=self.s.el['icon cmn_block']).xpath
        self.outbd_sec = outbd_sec = self.s.be.icon(attr=self.s.el['icon cmn_block'], num=2).xpath
        time.sleep(6)
        self.s.deleteInterfaces()
        self.step.genStep('Add new shaper for inbound.')
        self.btn_inbd = self.s.be.button(ui_name=self.s.el['button def_inbound'])
        self.btn_inbd.click(0.5)
        self.s.be.button(ui_name=self.s.el['button def_add_shaper'], section=inbd_sec).click(0.5)
        for md in [[inbd_sec, 'inbound'], [outbd_sec, 'outbound']]: 
            if md[1] == 'outbound':
                self.s.be.button(ui_name=self.s.el['button def_outbound']).click(0.5)
            self.exp_ui_data = {}
            self.step.genStep('Do some settings in the default shaper.')
            wan_val = {self.s.el['table hdr_tn']:genRandomChar("alphabet", 8),
                        self.s.el['table hdr_pri']:str(random.randint(1,10)),
                        self.s.el['table hdr_min_mb']:str(random.randint(0,100)),
                        self.s.el['table hdr_ew']:str(random.randint(0,10000)),
                        self.s.el['table hdr_max_mb']:str(random.randint(0,100)),
                        self.s.el['table hdr_mwt']:str(random.randint(1,1000000)),
                        self.s.el['table hdr_rl']:str(random.randint(0,4000000000))}
            self.test_row = str(random.randint(1,10))
            self.def_name = self.s.tb.data(columns=[self.s.el['table hdr_tn']])[int(self.test_row)-1][0]
            self.s.tb.set(row=self.test_row, value=wan_val)
            self.__save(md[1])
            
            exp_data = [self.test_row,
                        wan_val[self.s.el['table hdr_tn']],
                        wan_val[self.s.el['table hdr_pri']],
                        wan_val[self.s.el['table hdr_min_mb']],
                        wan_val[self.s.el['table hdr_ew']],
                        wan_val[self.s.el['table hdr_max_mb']],
                        wan_val[self.s.el['table hdr_mwt']],
                        '{:,}'.format(int(wan_val[self.s.el['table hdr_rl']]))]
            self.def_ui_wan = def_ui_wan = 'Total Wan'
            self.__verifyUiData(def_ui_wan,exp_data, md[0])
            self.exp_ui_data[def_ui_wan]=self.s.tb.data()
            self.__verifyRest(def_ui_wan, md[1])
            
            for shaper in self.interface:
                #Add shaper
                self.step.genStep('Add a new shaper(%s).' % shaper)
                self.s.be.button(ui_name=self.s.el['button def_add_shaper'], section=md[0]).click()
                
                if md[1] == 'outbound':
                    crt_shaper_sec = self.s.be.icon(attr=self.s.el['icon dialog_crt_shp_out']).xpath
                else:
                    crt_shaper_sec = self.s.be.icon(attr=self.s.el['icon dialog_crt_shp']).xpath
                self.s.be.select(ui_name=self.s.el['select full_shaper_name'], section=crt_shaper_sec).set(shaper)
                self.s.be.button(ui_name=self.s.el['button add'], section=crt_shaper_sec).click(1)
                self.__save(md[1])
                self.step.genStep("Verify the '%s' shaper is added." % shaper)
                assert_true(shaper in self.s.be.select(comment='Shaper List', section=md[0]).options)
                
                self.step.genStep("Switch to '%s' shaper, verify the table title is same as the interface name." % shaper)
                self.s.be.select(comment='Shaper List', section=md[0]).set(shaper)
                assert_true(self.s.be.text(ui_name=self.s.be.select(comment='Shaper List', section=md[0]).value, 
                            section=self.s.be.icon(attr=self.s.el['icon margin_ctn'], attr_partial=False, section=md[0]).xpath).is_displayed())
                
                if md[1] == 'outbound':       
                    self.step.genStep("Verify '%s' link is hidden." % self.s.el['link def_restore_defaults'])
                    assert_false(self.s.be.link(ui_name=self.s.el['link def_restore_defaults'], section=md[0]).is_displayed())
                
                self.step.genStep("Verify values of the '%s' shaper are same as the interface WAN." % shaper)
                ui_data = self.s.tb.data()
                self.step.genInfo("'{0}' shaper UI report data: {1}, 'wan' shaper Rest data: {2}.".format(shaper,ui_data, self.exp_ui_data[def_ui_wan]))
                assert_equal(sorted(ui_data),sorted(self.exp_ui_data[def_ui_wan]))
                self.exp_ui_data[shaper]=ui_data
                
                self.__verifyRest(shaper, md[1])
    
                #Modify shaper
                self.step.genStep('Change the name and other values of one entry in the new shaper and save settings.')
                new_shaper_val = {self.s.el['table hdr_tn']:genRandomChar("alphabet", 8),
                                    self.s.el['table hdr_pri']:str(random.randint(1,10)),
                                    self.s.el['table hdr_min_mb']:str(random.randint(0,100)),
                                    self.s.el['table hdr_ew']:str(random.randint(0,10000)),
                                    self.s.el['table hdr_max_mb']:str(random.randint(0,100)),
                                    self.s.el['table hdr_mwt']:str(random.randint(1,1000000)),
                                    self.s.el['table hdr_rl']:str(random.randint(0,4000000000))}
                self.s.tb.set(row=self.test_row, value=new_shaper_val)
                self.__save(md[1])
                
                exp_data = [self.test_row,
                            new_shaper_val[self.s.el['table hdr_tn']],
                            new_shaper_val[self.s.el['table hdr_pri']],
                            new_shaper_val[self.s.el['table hdr_min_mb']],
                            new_shaper_val[self.s.el['table hdr_ew']],
                            new_shaper_val[self.s.el['table hdr_max_mb']],
                            new_shaper_val[self.s.el['table hdr_mwt']],
                            '{:,}'.format(int(new_shaper_val[self.s.el['table hdr_rl']]))]
                self.__verifyUiData(shaper,exp_data,md[0])
                self.exp_ui_data[shaper]=self.s.tb.data()
                
                self.__verifyRest(shaper, md[1])
                
                for x in list(self.exp_ui_data.keys()):
                    if x != shaper:
                        self.exp_ui_data[x][int(self.test_row)-1][1]=new_shaper_val[self.s.el['table hdr_tn']]
                        self.step.genStep("Switch to the '%s' shaper." % x)
                        self.s.be.select(comment='Shaper List', section=md[0]).set(x)
                        
                        self.step.genStep("Verify the name is changed automatically, but the other values are not changed.")
                        ui_data = self.s.tb.data()
                        self.step.genInfo("'{0}' shaper UI report data: {1}, 'wan' shaper Rest data: {2}.".format(shaper,ui_data, self.exp_ui_data[x]))
                        assert_equal(sorted(ui_data),sorted(self.exp_ui_data[x]))
               
                        self.__verifyRest(x, md[1])
                        
            for shaper in self.interface:
                self.step.genStep("Delete the '%s' shaper." % shaper)
                self.s.deleteInterfaces(shaper)
                self.step.genStep("Verify the '%s' shaper is deleted." % shaper)
                assert_true(shaper not in self.s.be.select(comment='Shaper List', section=md[0]).options)
                
                self.step.genStep('Verify the UI data is consistent with Rest API.')
                tb_rst = getShaperByRestURL()[shaper]
                self.step.genInfo("'{} shaper Rest data: {}.".format(shaper,tb_rst))
                assert_equal(tb_rst,{})
            
    def tearDown(self):
        try:
            self.s.be.button(ui_name=self.s.el['button def_outbound']).click(0.5)
            self.s.deleteInterfaces()
            self.s.be.link(ui_name=self.s.el["link def_restore_defaults"], section=self.outbd_sec).click()
            self.s.tb.set(row=self.test_row,value={self.s.el['table hdr_tn']:self.def_name})
            self.__save()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            spsession.execute(self.cmd_wan0)
            spsession.execute(self.cmd_wan)
            spsession.execute('write memory')
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.old_rest_dict['sysConfig'], 'modeIfs':self.old_rest_dict['modeIfs'], 'dpRoutes':self.old_rest_dict['dpRoutes']})
            rebootApp(spsession, wait_time=1)
            spsession.close()
            time.sleep(30)
