from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import random

class SupportLogSetting(ApplianceMgmt):
    def __init__(self):
        super(SupportLogSetting, self).__init__(["Support", "Log Settings"])
        self.ens = self.be.el['vxoa_support_log_set']
        self.tb(index=self.ens['table hdr_rcv'])

    def getCfgShown(self):
        """
        Get the configuration of "Log Setting" except the log receiver from web page.
        Return: A dict like this: {"min_priority":"Emergency","threshold_size":52428800,"keep_number":30,"auditlog":"local0","flow":"local2","system":"local1"}
        """
        cfg_shown = {}
        min_level = self.be.select(ui_name=self.ens['text log_cfg_min_level'])
        max_size = self.be.inputbox(ui_name=self.ens['text log_cfg_max_size'])
        keep_num = self.be.inputbox(ui_name=self.ens['text log_cfg_keep_num'])
        fac_sys = self.be.select(ui_name=self.ens['text log_fac_system'], num=2)
        fac_audit = self.be.select(ui_name=self.ens['text log_fac_audit'])
        fac_flow = self.be.select(ui_name=self.ens['text log_fac_flow'])
        for elmt in [[min_level, 'min_priority'], [max_size, 'threshold_size'], \
                    [keep_num, 'keep_number'], [fac_sys, 'system'], [fac_audit, 'auditlog'], [fac_flow, 'flow']]:
            cfg_shown.update({elmt[1]: elmt[0].value})
        cfg_shown.update({'threshold_size': int(cfg_shown['threshold_size'])})
        cfg_shown.update({'keep_number': int(cfg_shown['keep_number'])})
        return cfg_shown
        
    def setLogCfg(self, cfg_dict):
        """
        Set the configuration of "Log Setting" except the log receiver from web page.
        cfg_dict: A dict like this: {"min_priority":"Emergency","threshold_size":52428800,"keep_number":30,"auditlog":"local0","flow":"local2","system":"local1"}
        """
        min_level = self.be.select(ui_name=self.ens['text log_cfg_min_level'])
        max_size = self.be.inputbox(ui_name=self.ens['text log_cfg_max_size'])
        keep_num = self.be.inputbox(ui_name=self.ens['text log_cfg_keep_num'])
        fac_sys = self.be.select(ui_name=self.ens['text log_fac_system'], num=2)
        fac_audit = self.be.select(ui_name=self.ens['text log_fac_audit'])
        fac_flow = self.be.select(ui_name=self.ens['text log_fac_flow'])
        for elmt in [[min_level, 'min_priority'], [max_size, 'threshold_size'], \
                    [keep_num, 'keep_number'], [fac_sys, 'system'], [fac_audit, 'auditlog'], [fac_flow, 'flow']]:
            elmt[0].set(cfg_dict[elmt[1]])
    
    def getLogReceiverThrURL(self):
        """
        Get the log receivers through rest URL.
        Return a list like this: 
        """
        rcvrs = applianceGet(RestURL.LOGGING_REMOTE)
        rcvrs_list = []
        for rcvr in rcvrs:
            rcvr_list = []
            rcvr_list.append(rcvr['ip'])
            rcvr_list.append(rcvr['self']['min_severity'])
            rcvr_list.append(rcvr['self']['fac'])
            rcvrs_list.append(rcvr_list)
        return rcvrs_list
        
    def delLogReceiver(self, ip):
        """
        Delete the log receiver specified by IP.
        """
        del_icon = self.be.icon(ui_name=ip, attr='ui-icon ui-icon-closethick centerDiv')
        del_icon.click()
    
    def addLogReceiver(self, ip, severity=None, facility=None):
        """
        Add a remote log Receiver.
        """
        btn_add = self.be.button(ui_name=self.ens['button def_add'])
        btn_add.click()
        set_data = {self.ens['table hdr_rcv']:ip}
        if severity != None:
            set_data.update({self.ens['table hdr_min']:severity})
        if facility != None:
            set_data.update({self.ens['table hdr_fac']:facility})
        self.tb.set(value=set_data)  
