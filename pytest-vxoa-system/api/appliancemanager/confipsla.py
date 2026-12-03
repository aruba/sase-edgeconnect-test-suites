from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import *
import logging,time,re
logger = logging.getLogger(__name__)

class ConfIpsla(ApplianceMgmt):
    def __init__(self):
        super(ConfIpsla, self).__init__(["Configuration", "IP SLA"])
        self.el = self.be.el['vxoa_conf_ipsla']
    
    def confIpsla(self, monitor=None, down_action=None, up_action=None, comment=None, toggle=True):
        """
        Configure settins on dialog "IP SLA Rule".
        toggle: bool
        monitor: dict
        down_action: dict
        up_action: dict
        comment: string
        """
        if toggle:
            logger.info("Toggle ON.")
            self.be.icon(attr=self.el['icon toggle_on'], comment='ON').click()
        else:
            logger.info("Toggle OFF.")
            self.be.icon(attr=self.el['icon toggle_off'], comment='OFF').click()
            
        if monitor:
            logger.info("Set Monitor with '%s'." % monitor[self.el['select monitor']])
            self.be.select(ui_name=self.el['select monitor'], section=self.el['section add_ipsla']).set(monitor[self.el['select monitor']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=self.el['icon monitor'], comment='Monitor').xpath
            for element, val in list(monitor.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element == self.el['select interface']:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element == self.el['textarea address']:
                    self.be.textarea(ui_name=element, section=sec).set(val)
                elif element == self.el['select monitor']:
                    continue
                elif element == self.el['inputbox interval']:
                    self.be.inputbox(ui_name=element).set(val)
                else:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
        
        if down_action:
            logger.info("Set Down Action with '%s'." % down_action[self.el['select down_act']])
            self.be.select(ui_name=self.el['select down_act'], section=self.el['section add_ipsla']).set(down_action[self.el['select down_act']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=self.el['icon down_act'], comment='Down Action').xpath
            for element, val in list(down_action.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element in [self.el['select interface'], self.el['select tunnel']]:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element in [self.el['inputbox priority'], self.el['inputbox delta']]:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
                elif element == self.el['select down_act']:
                    continue
        
        if up_action:
            logger.info("Set Up Action with '%s'." % up_action[self.el['select up_act']])
            self.be.select(ui_name=self.el['select up_act'], section=self.el['section add_ipsla']).set(up_action[self.el['select up_act']])
            time.sleep(2)
            self.waitWaitingDialogInvisiable()
            sec = self.be.icon(attr=self.el['icon up_act'], comment='Up Action').xpath
            for element, val in list(up_action.items()):
                logger.info("Set %s with '%s'." % (element, val))
                if element in [self.el['select interface'], self.el['select tunnel']]:
                    self.be.select(ui_name=element, section=sec).set(val)
                elif element in [self.el['inputbox priority'], self.el['inputbox delta']]:
                    self.be.inputbox(ui_name=element, section=sec).set(val)
                elif element == self.el['select down_act']:
                    continue
        
        if comment:
            self.be.textarea(ui_name=self.el['textarea comment'], section=self.el['section add_ipsla']).set(comment)
        
        
    def getIpslaRest(self, other_app='no'):
        results = []
        config_data = applianceGet(RestURL.IPSLA_CONFIG_MANAGERS, other_app)
        state_data = applianceGet(RestURL.IPSLA_STATE_MANAGERS, other_app)
        for mgr_id, mgr in list(config_data.items()):
            rule = [mgr['enable']]
            opr_key = list(mgr['operation'].keys())[0]
            opr = mgr['operation'][opr_key]
            if opr['type'] == 'port-monitor':
                rule += ['Interface', opr['port-name'], mgr['interval']]
            elif opr['type'] == 'ip-monitor':
                rule += ['Ping', opr['ip-monitor-ip'], opr['port-name'], opr['ka'], opr['up-thresh'], opr['dn-thresh'], mgr['interval']]
            else:
                rule += ['VRRP Monitor', opr['port-name'], mgr['interval']]
            down_action = [x.strip() for x in re.split(r'on port|by|alias|Delta of', state_data[mgr_id]['dn_action_type'])]
            up_action = [x.strip() for x in re.split(r'on port|by|alias', state_data[mgr_id]['up_action_type'])]
            if config_data[mgr_id]['upAction'] == 'def-subnet': up_action = ['Default Subnet Action']
            if config_data[mgr_id]['upAction'] == 'def-vrrp': up_action = ['VRRP Default']
            if down_action[0] == 'Subnet Metric': down_action[0] = 'Modify Subnet Metric'
            if down_action[0] == 'Subnet Sharing disabled': down_action[0] = 'Disable Subnet Sharing'
            if down_action[0] == 'Default Subnet Sharing': down_action[0] = 'Default Subnet Action'
            if down_action[0] == 'Subnet Advertise': down_action[0] = 'Advertise Subnets'
            if 'priority' in down_action[0]: down_action[0] = down_action[0].replace('priority', 'Priority')
            if 'priority' in up_action[0]: up_action[0] = up_action[0].replace('priority', 'Priority')
            rule += down_action + up_action + [mgr['comment'], state_data[mgr_id]['curr_status_detail']]
            results.append(rule)
        return results
        
