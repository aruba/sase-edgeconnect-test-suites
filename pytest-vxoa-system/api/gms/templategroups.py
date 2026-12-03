from .report import TabReport
from api.common.utils import netmaskConvertor
from api.common.appliancerestsession import applianceGet, RestURL
import time
import logging
import re
import random
logger=logging.getLogger(__name__)

class TemplateGroups(TabReport):
    """
    Load Template Groups tab from UI
    """
    def __init__(self):
        super(TemplateGroups, self).__init__()
        self.el = self.be.el['gms_templates']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_cfg_templates']]
        
    def addTempGroup(self,groupname):
        self.be.text(ui_name=self.el['text add']).click(1)
        self.be.inputbox(ui_name=self.el['inputbox tg_name']).set(groupname)
        self.be.button(ui_name = self.el['button save'], section = self.el['section createtg']).click(3)
        self.waitWaitingDialogInvisiable()
        logger.info("Template Group '%s' is added." % groupname)
        time.sleep(3)
    
    def saveAsTempGroup(self,groupname):
        self.be.button(ui_name = self.el['button saveas'], section=self.be.icon(attr=self.el['icon temp_control_panel']).xpath).click(1)
        self.be.inputbox(ui_name=self.el['inputbox tg_name']).set(groupname)
        self.be.button(ui_name = self.el['button save'], section = self.el['section createtg']).click(3)
        self.waitWaitingDialogInvisiable()
        logger.info("Template Group '%s' is added." % groupname)
        time.sleep(3)
        
    def delTempGroup(self,groupnames=None):
        if isinstance(groupnames,str):
            groupnames = [groupnames]
        elif groupnames is None:
            groupnames = self.be.select(ui_name=self.el['section temp_group']).options
            groupnames.remove(self.el['default_temp_group'])
        for groupname in groupnames:
            self.be.select(ui_name=self.el['section temp_group']).set(groupname)
            time.sleep(1)
            self.be.text(ui_name=self.el['text del']).click(1)
            self.be.button(ui_name=self.el['button delete'],section=self.el["section deletetg"]).click(3)
            self.waitWaitingDialogInvisiable()
            logger.info("Template Group '%s' is deleted." % groupname)
    
    def applyTemp(self,temps,timeout=30):
        self.selectTemplates(temps)
        used_list = self.getTempList()
        for temp in used_list:
            if temp not in temps:
                self.removeTemplate(temp)
        self.be.button(ui_name=self.el['button save'],section=self.be.icon(attr=self.el['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        self.waitWaitingDialogInvisiable()
        self.be.button(ui_name=self.el['button apply_templates']).click(5)
        self.be.button(ui_name=self.el['button apply'], ignore_hidden=True,section=self.el['section apply_templates']).click(1)
        self.waitProgressBarInvisiable(timeout)
        time.sleep(3)
        status = self.getApplyStatus()
        self.be.button(ui_name=self.el['button close'], ignore_hidden=True,section=self.el['section apply_templates']).click(1)
        return status
        
    def getApplyStatus(self):
        '''
        Get appliance status in apply dialog
        return: {"appliance1": {"template1": "status1", "template2": "status2"}}
        '''
        temp_name = {'system':self.el['link tn_system'],
                     'tunnels':self.el['link tn_tunnel'],
                     'routeMaps':self.el['link tn_route_policies'],
                     'qosMaps':self.el['link tn_qos_policies'],
                     'optmap':self.el['link tn_opt_policies'],
                     'acls':self.el['link tn_acls'],
                     'shaper':self.el['link tn_shaper'],
                     'userApps':self.el['link tn_uda'],
                     'userAppGroups':self.el['link tn_app_groups'],
                     'sslCerts':self.el['link tn_sslcerts'],
                     'sslCACerts':self.el['link tn_sslcacerts'],
                     'saasOptimization':self.el['link tn_saas_optimization'],
                     'thresholdCrossingAlert':self.el['link tn_tca'],
                     'authentication':self.el['link tn_auth_radius_tacacs'],
                     'snmp':self.el['link tn_snmp'],
                     'netflow':self.el['link tn_netflow'],
                     'dns':self.el['link tn_dns'],
                     'logging':self.el['link tn_logging'],
                     'datetime':self.el['link tn_datetime'],
                     'banners':self.el['link tn_banners'],
                     'webconfig':self.el['link tn_session_mgmt'],
                     'users':self.el['link tn_users'],
                     'natMaps':self.el['link tn_nat'],
                     'sslSubstituteCerts':self.el['link tn_sslforsaas'],
                     'vrrp':self.el['link tn_vrrp'],
                     'cloudPortalRegistration':self.el['link tn_cloud_portal_registration'],
                     'peerPriorityList':self.el['link tn_peer_priority'],
                     'httpsCertsUpload':self.el['link tn_https_certificate']
                     } 
                     
        tb = self.tb(table=self.el['section apply_templates'])
        status = {}
        for row in tb.data():
            if row[0] in status:
                status[row[0]].update({temp_name[row[1]]:row[-1]})
            else:
                status[row[0]] = {temp_name[row[1]]:row[-1]}
        logger.info("Dialog apply status: %s" % status)
        return status

    def selectTemplates(self, temps):
        if isinstance(temps,str):
            temps = [temps]
        for temp in temps:
            self.switchTemplate(temp)
            logger.info("'%s' template is Selected." % temp)
        
    def deselectAllTemplates(self):
        for temp in self.getTempList():
            self.removeTemplate(temp)
    
    def switchTemplate(self, temp_name):
        """
        Switch to the specified template.
        temp_name: the target template name
        """
        self.expandTemplateList()
        dst = self.be.icon(attr=self.be.el['gms_templates']['icon used_list'],ignore_hidden=True).loc
        if temp_name not in self.getTempList():
            src = self.be.text(ui_name=temp_name, section=self.be.icon(attr=self.be.el['gms_templates']['icon unused_list'],ignore_hidden=True).loc).loc
            self.be.action_chains.drag_and_drop(src, dst).perform()
        self.be.text(ui_name=temp_name, section=dst).click(3)
    
    def removeTemplate(self, temp_name):
        """
        Remove template from used list to unused list.
        temp_name: the target template name
        """
        self.expandTemplateList()
        src = self.be.icon(attr=self.be.el['gms_templates']['icon used_list'],ignore_hidden=True).loc
        dst = self.be.icon(attr=self.be.el['gms_templates']['icon unused_list'],ignore_hidden=True).loc
        if temp_name in self.getTempList():
            self.be.action_chains.drag_and_drop(self.be.text(ui_name=temp_name, section=src).loc, dst).perform()
    
    def expandTemplateList(self, expand=True):
        """
        Expand or Collapse the unused template list.
        expand: True - click "Show All" to expand the list
                False - click "Hide All" to collapse the list
        """
        expand_el = self.be.icon(attr=self.be.el['gms_templates']['icon expand'], comment="Show All" if expand else "Hide All")
        if (expand_el.text == "Hide All") ^ expand:
            expand_el.click()
    
    def activeTemplate(self):
        """
        Get the active template name.
        Return: the active template name
        """
        for i in range(3):
            try:
                active_temp = self.ui.getLocator("template_sel").text
                break
            except Exception:
                logger.info('Retrieve active template.')
                time.sleep(2)
        return active_temp
    
    def switchTempGroup(self, group_name):
        """
        Switch to the specified template group.
        group_name: the target template group name
        """
        self.ui.selectOption("template_group_list",group_name)
        time.sleep(2)
    
    def TempGroupList(self):
        """
        Get the template group list.
        Return: the active template group list
        """
        option_list = self.ui.getSelectOptionList("template_group_list")
        logger.info("The Template Group list: %s" % option_list)
        return option_list
        
    def parseOptRest(self, rest):
        results = {}
        for map_name in list(rest['data'].keys()):
            results[map_name] = []
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                netmem_mode = rule['set']['0']['netmem_mode']
                if netmem_mode == 0:
                    netmem_mode_text = 'disabled'
                elif netmem_mode == 1:
                    netmem_mode_text = 'balanced'
                elif netmem_mode == 2:
                    netmem_mode_text = 'minimize latency'
                elif netmem_mode == 3:
                    netmem_mode_text = 'maximize reduction'
                header_ena = rule['set']['0']['header_ena']
                payload_ena = rule['set']['0']['payload_ena']
                proxy_type = rule['set']['0']['proxy_type']
                if proxy_type == 'none':
                    accel = False
                    proto = 'none'
                elif proxy_type == 'tcp-only':
                    accel = True
                    proto = 'none'
                else:
                    accel = True
                    proto = proxy_type
                results[map_name].append([str(rule['self']), desc, netmem_mode_text, header_ena, payload_ena, accel, proto, rule['comment']])
        return results
    
    def parseQosRest(self, rest, other_app='no'):
        tc = applianceGet(RestURL.TRAFFIC_CLASS, other_app)
        results = {}
        for map_name in list(rest['data'].keys()):
            results[map_name] = []
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                tc_key = str(rule['set']['0']['traffic_class'])
                tc_text = tc_key if tc[tc_key]['name'] == '' else "%s - %s" % (tc_key, tc[tc_key]['name'])
                lan_qos = rule['set']['0']['lan_qos']
                wan_qos = rule['set']['0']['wan_qos']
                results[map_name].append([str(rule['self']), desc, tc_text, lan_qos, wan_qos, rule['comment']])
        return results

    def parseRouteRest(self, rest):
        results = {}
        for map_name in list(rest['data'].keys()):
            results[map_name] = []
            for rule in list(rest['data'][map_name]['prio'].values()):
                desc = self.parseMatchCriteria(rule['match']['0'])
                dest = ''
                path = ''
                if rule['set']['0']['peer']:
                    dest = rule['set']['0']['peer']
                    path = rule['set']['0']['auto_mod']
                elif rule['set']['0']['auto_ena']:
                    dest = 'auto optimized'
                    path = rule['set']['0']['auto_mod']
                elif rule['set']['0']['tun_pri']:
                    dest = rule['set']['0']['tun_pri']
                elif rule['set']['0']['drop_ena']:
                    dest = 'drop'
                elif not rule['set']['0']['passthru_shape_ena']:
                    dest = 'pass-through-unshaped'
                else:
                    dest = 'pass-through'
                if path == 'balance':
                    pth = 'load balance'
                elif path == 'preferred-if':
                    pth = '%s preferred' % rule['set']['0']['auto_prefif']
                else:
                    pth = path
                down = rule['set']['0']['down_action']
                results[map_name].append([str(rule['self']), desc, dest, pth, down, rule['comment']])
        return results
    
    def parseAclsRest(self, rest):
        results = {}
        for map_name in list(rest.keys()):
            results[map_name] = []
            for rule in list(rest[map_name]['entry'].values()):
                desc = self.parseMatchCriteria(rule)
                permit = 'permit' if rule['permit'] else 'deny'
                results[map_name].append([str(rule['self']), desc, permit, rule['comment']])
        return results
    
    def parseUDA(self, rest_data):
        results = []
        columns = ['self', 'name', 'proto', 'src_ip_range', 
                 'dst_ip_range', 'dst_port_range', 'dscp', 'vlan']
        for key,raw_entry in list(rest_data.items()):
            entry = []
            list(map(lambda x: entry.append(str(raw_entry[x])), columns))
            results.append(entry)
        return results

    def parsePeerPriorityRest(self, rest):
        results = []
        for entry in list(rest['peerlist'].values()):
            peer_name = entry['self']
            weight = str(entry['peer_weight'])
            results.append([peer_name,weight])
        logger.info("Peer Priority: %s" % results)
        return results
    
    def parseTunnelRest(self, rest_dict):
        """
        {'map_name':{'priorty': [xx,yy,zz]}}
        """
        result = {}
        for tunnel in list(rest_dict.keys()):
            if tunnel not in ['default', 'pass-through', 'pass-through-unshaped']:
                result[tunnel] = []
                result[tunnel].append(rest_dict[tunnel]['admin'])
                result[tunnel].append(rest_dict[tunnel]['mode'])
                result[tunnel].append(rest_dict[tunnel]['max_bw_auto'])
                result[tunnel].append(rest_dict[tunnel]['pkt']['coalesce_enable'])
                result[tunnel].append(rest_dict[tunnel]['pkt']['reorder_wait'])
                result[tunnel].append(rest_dict[tunnel]['pkt']['fec_enable_str'])
                result[tunnel].append(rest_dict[tunnel]['auto_mtu'])
                result[tunnel].append(rest_dict[tunnel]['threshold']['retry_count'])
                result[tunnel].append(rest_dict[tunnel]['ctrl_pkt']['dscp'])
                result[tunnel].append(rest_dict[tunnel]['threshold']['latency'])
                result[tunnel].append(rest_dict[tunnel]['threshold']['loss']/100)
                result[tunnel].append(rest_dict[tunnel]['threshold']['jitter'])
                result[tunnel].append(rest_dict[tunnel]['threshold']['fastfail-wait-base'])
                result[tunnel].append(rest_dict[tunnel]['threshold']['fastfail-wait-rtt'])
        return result
    
    def getTempList(self):
        """
        Return all template names
        """
        self.be.driver.implicitly_wait(3)
        elements_tmp = self.ui.getLocators("templates")
        self.be.driver.implicitly_wait(30)
        temp_names = [x.text for x in elements_tmp]
        logger.info("Selected templates: %s" % temp_names)
        return temp_names
        
    def getMapList(self):
        """
        Get the map list.
        Return: the map list
        """
        option_list = self.ui.getSelectOptionList("template_map_list")
        logger.info("The Map list: %s" % option_list)
        return option_list
    
    def switchMap(self, map_name):
        """
        Switch to the specified map
        map_name: the target policy map name
        """
        self.ui.selectOption("template_map_list",map_name)
        
    def setMapActive(self, select=True):
        """
        Enable/Disale the map will be active or not 
        select: select=True means the map will be active after applying. select=False means the map will not be active.
        """
        loc = self.ui.getLocator("template_map_active_cbox")
        if loc.is_selected() ^ select:
            loc.click()
        time.sleep(0.2)

    def parseSystemRest(self, other_app='no'):
        """
        {priorty': xx}
        """
        rest1 = applianceGet(RestURL.SYSTEM, other_app)
        rest4 = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, other_app)
        rest6 = applianceGet(RestURL.WANNEXTHOPHEALTH_CONFIG, other_app)
        result = {}

        el = self.be.el['gms_templates_system']
        result[el['checkbox ip_id_opt']] = rest1['auto_ipid']
        result[el['checkbox tcp_opt']] = rest1['auto_syn']
        result[el['select flow_failure']] = rest1['dpc']['tunfail']
        result[el['checkbox hair_pin']] = rest1['int_hairpin']

        result[el['checkbox share_subnet']] = rest1['auto_subnet']['self']
        result[el['checkbox local_lan_subnet']] = rest1['auto_subnet']['add_local_lan']
        result[el['checkbox local_wan_subnet']] = rest1['auto_subnet']['add_local_wan']
        result[el['inputbox metric']] = str(rest1['auto_subnet']['add_local_metric'])

        result[el['checkbox encrypt_disk']] =rest1['disk_encrypt_enable']
        result[el['select excess_policy']] = rest1['excess_flow']['policy']

        result[el['checkbox enable_health']] = rest6['enable']
        result[el['inputbox retry_count']] = str(rest6['retry_count'])
        result[el['inputbox interval']] =  str(rest6['interval'])
        result[el['inputbox hold_down_count']] = str(rest6['hold_down_count'])

        result[el['checkbox ssl_no_ipsec']] = rest1['ipsec_override']
        result[el['checkbox loop_test']] = rest1['bridge_loop_test']
        result[el['checkbox saas_opt']] = rest4['enable']
        result[el['checkbox igmp_snooping']] = rest1['igmp_snooping']
        result[el['checkbox pass_through']] = rest1['passthru_to_sender']
        return result
    
    def parseSpPortalRest(self, rest_dict):
        result = {}
        el = self.be.el['gms_templates_cloud_portal_registration']
        result[el['inputbox host']] = rest_dict['host']
        result[el['inputbox port']] = str(rest_dict['port'])
        return result

    def parseAppGroupsRest(self, rest_dict):
        """
        rest_dict: {groupname1: {'app1':'app1','app2':'app2'...},
                    
                    groupname2: {'app1':'app1','app2':'app2'...},
                    ......
                    }
        return: list of lists, [[groupname1,[app1,app2,...]], [groupname2,[app1,app2,...]]...]
        """
        result = []
        for grp in list(rest_dict.keys()):
            result.append([grp,sorted(rest_dict[grp].values())])
        return result

    def applyAppGroups(self, app_groups):
        """
        Prerequisite: Appliance selected, AG template selected
        app_groups: list of lists like return of parseAppGroupsRest()
        """
        els = self.be.el['gms_templates']
        ag_els = self.be.el['gms_templates_appgroups']
        for entry in app_groups:
            self.be.button(ui_name = ag_els['button add_group']).click(1)
            self.tb.set(value = {ag_els['table hdr_grpname']:entry[0]})
            self.tb.select(column = ag_els['table hdr_apps'])
            self.be.button(ui_name = ag_els['button select_opts']).click()
            self.be.text(ui_name = ag_els['text unselect_all_app']).click()
            for app in entry[1]:
                self.be.checkbox(ui_name = app, section = ag_els['section appslist']).click()
        self.be.button(ui_name = els['button save']).click(5)
        self.be.button(ui_name = els['button apply_templates']).click(1)
        self.be.button(ui_name = els['button apply']).click()
        self.waitProgressBarInvisiable()
        self.be.button(ui_name = els['button close']).click()

    def getAllAppsList(self):
        """
        return: a list of all applications for application groups
        """
        el_apps = self.ui.getLocators("template_appgroups_apps")
        return [x.get_attribute("value") for x in el_apps] 
    
    def parseSNMPRest(self, rest_data):
        """
        {'Enable SNMP':True, ...}
        """
        results = {}
        results["Enable SNMP"] = rest_data["auto_launch"]
        results["Enable SNMP Traps"] = rest_data["traps"]["enable"]
        results["Read-Only Community"] = rest_data["access"]["rocommunity"]
        
        results["Enable SNMP V1/V2"] = rest_data["traps"]["enable"]
        results["Default Trap Community"] = rest_data["traps"]["trap_community"]
        
        results["SNMP V3"] = []
        if "v3" in list(rest_data.keys()):
            for val in list(rest_data["v3"]["users"].values()):
                entry = [val["self"]]
                if val["hash_type"] == 'sha': entry.append("SHA1")
                entry.append(val["auth_key"])
                entry.append(val["privacy_type"].upper())
                entry.append(val["privacy_key"])
                results["SNMP V3"].append(entry)
        
        results["Trap Receivers"] = []
        if "trapsink" in list(rest_data.keys()):
            for val in list(rest_data["trapsink"]["sink"].values()):
                entry = [val["self"]]
                entry.append(val["community"])
                if val["type"] == 'trap-v1': entry.append("v1")
                else: entry.append("v2c")
                entry.append(val["enable"])
                results["Trap Receivers"].append(entry)
        return results

    def parseNetFlowRest(self, other_app='no'):
        """
        Return the NetFlow rest data as a dict
        """
        rest_data = applianceGet(RestURL.NETFLOW, other_app)
        result = {}
        result['Flow Exporting Enabled'] = rest_data['enable']
        result['Active Flow Timeout'] = str(rest_data['active_timeout'])
        result['WAN Tx'] = rest_data['if_wan_tx']
        result['WAN Rx'] = rest_data['if_wan_rx']
        result['LAN Tx'] = rest_data['if_lan_tx']
        result['LAN Rx'] = rest_data['if_lan_rx']
        tmp = [[rest_data['ipaddr1'], str(rest_data['port1'])],
               [rest_data['ipaddr2'], str(rest_data['port2'])]]
        result['Collectors'] = [x for x in tmp if x[0]!='0.0.0.0' or x[1]!='2055']
        return result
    
    def parseDNSRest(self, rest_data):
        el = self.be.el['vxoa_admin_dns']
        results = {}
        for i,j in enumerate([el['inputbox def_ns_pri_dns'],el['inputbox def_ns_sec_dns'],el['inputbox def_ns_ter_dns']],1):
            results[j] = rest_data['nameserver']['%s' % i]['address']
        results['domainname'] = []
        for i in range(1,len(list(rest_data['domain_search'].keys()))+1):
            results['domainname'].append(rest_data['domain_search']['%s' % i]['domainname'])
        return results
        
    def setAuthOrderRandomly(self):
        """
        Set authentication order randomly.
        Return: The new configuration of the authentication order, like this: ['RADIUS Server', 'Local', 'TACACS+ Server']
        """
        ens = self.be.el['gms_template_auth']
        order_sels = [self.be.select(ui_name=ens['select auth_order_first'], axes='following-sibling', section=self.be.icon(attr=ens['section order']).loc), \
                        self.be.select(ui_name=ens['select auth_order_second'], axes='following-sibling', section=self.be.icon(attr=ens['section order']).loc), \
                        self.be.select(ui_name=ens['select auth_order_third'], axes='following-sibling', section=self.be.icon(attr=ens['section order']).loc)]
        order_sels_index = [[0, random.choice(['Local', 'RADIUS Server', 'TACACS+ Server'])], [1,random.choice(['None', 'Local', 'RADIUS Server', 'TACACS+ Server'])], \
                            [2, random.choice(['None', 'Local', 'RADIUS Server', 'TACACS+ Server'])]]
        random.shuffle(order_sels_index)
        order_sels[order_sels_index[0][0]].set('Local')
        order_sels[order_sels_index[1][0]].set(order_sels_index[1][1])
        order_sels[order_sels_index[2][0]].set(order_sels_index[2][1])
        return [order_sels[0].value, order_sels[1].value, order_sels[2].value]

    def getAuthServerCfgListByRest(self, svr_type = 'radius', other_app = 'no'):
        """
        svr_type: Can be 'radius', 'tacacs'.
        Return a 2-dimension list that contains all the configuration of server like this: [[svr_ip, svr_port, svr_key, svr_timeout, svr_retry, False],...]
        """
        cfg_dict = applianceGet(RestURL.AUTHENTICATION, other_app)[svr_type]['server']
        cfg_list = []
        if svr_type == 'tacacs':
            cols_seq = ['address', 'auth-port', 'auth-type', 'key', 'timeout', 'retransmit', 'enable']
        else:
            cols_seq = ['address', 'auth-port', 'key', 'timeout', 'retransmit', 'enable']
        for key in list(cfg_dict.keys()):
            svr_cfg = [key]
            for sub_key in cols_seq:
                if isinstance(cfg_dict[key][sub_key], bool):
                    svr_cfg.append(cfg_dict[key][sub_key])
                else:
                    svr_cfg.append(str(cfg_dict[key][sub_key]))
            cfg_list.append(svr_cfg)
        return cfg_list
        
    def getAuthOrderByRest(self, other_app = 'no'):
        """
        Return the configuration of authentication order like this: ['Local', 'None', 'RADIUS Server']
        """
        cfg_dict = applianceGet(RestURL.AUTHENTICATION, other_app)['aaa']['auth_method']
        value_map = {'local':'Local', 'radius':'RADIUS Server', 'tacacs+':'TACACS+ Server'}
        cfg_list = []
        cfg_list.append(value_map[cfg_dict['1']['name']])
        for str_num in ['2', '3']:
            if str_num in list(cfg_dict.keys()):
                cfg_list.append(value_map[cfg_dict[str_num]['name']])
            else:
                cfg_list.append('None')
        return cfg_list
        
    def getAuthInfoByRest(self, other_app = 'no'):
        """
        Return the configuration of authorization information like this: ['admin', 'remote-first']
        """
        cfg_dict = applianceGet(RestURL.AUTHENTICATION, other_app)['aaa']['author']
        value_map = {'remote-first':'Remote First', 'local-only':'Local Only', 'remote-only':'Remote Only'}
        cfg_list = []
        cfg_list.append(value_map[cfg_dict['map-order']])
        cfg_list.append(cfg_dict['default-user'])
        return cfg_list
        
    def uploadHTTPSCertificate(self, certs, passphrase=''):
        el = self.be.el['gms_templates_https_certificate']
        path = 'resources/certs/httpscerts/'
        self.be.radiobutton(ui_name=el['radiobutton def_custom']).set(True)
        self.be.button(ui_name=el['button def_upload']).click()
        self.be.uploadfile(ui_name=el['uploadfile add_dlg_cert'],num=2).set(path+certs[1]+'.crt')
        self.be.uploadfile(ui_name=el['uploadfile add_dlg_private_key'],num=3).set(path+certs[2]+'.key')
        self.be.inputbox(ui_name=el['inputbox add_dlg_passphrase']).set(passphrase)

