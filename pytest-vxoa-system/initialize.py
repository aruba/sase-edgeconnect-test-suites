from api.common.gms_apmgm_dependency import *
import logging
import os
import time,inspect
from api.common.gmsrestsession import *
import lab_credentials

logger.setLevel(logging.INFO)

class Initialization():
    
    def initialize(self):
        if os.getenv("SKIP_INIT") == 'yes':
            logger.info("Initialization is skipped!")
            return True
        
        result = []
        for init in os.getenv("INIT_RUN").split(','):
            try:
                result.append(eval("self.initialize_%s()" % init))
            except Exception as e:
                logger.info("%s initialization is failed: %s" % (init.upper(),e))
                Sel().quit()
                return False
        if False in result:
            return False
        return True
    
    def initialize_gms_version(self):
        GmsTestGlobals.getGMSVersion()
        logging.info('GMS version is: ' + GmsTestGlobals.GMSVERSION)
    
    def initialize_gms(self):
        """
        Initialzation script to delete any appliances in GMS which are 
        not related to our test bed and add the appliance to the GMS
        """
        if not GmsTestGlobals.isGmsSrvRunning():
            logger.info("GMS service has not been started")
            return False
        self.initialize_gms_version()
        
        logger.info("GMS initialization is in progress...")
        target_app_node = GmsTestGlobals().getTestbed().SPs()
        target_app_ips = [x['mgmt_addr'] for x in target_app_node]
        current_app_node = getGmsRestSession(GmsRestURL.APPLIANCE)
        current_app_ips = [x['IP'] for x in current_app_node]
        
        #Delete unrelated appliance(s)
        for node in current_app_node:
            if node['IP'] not in target_app_ips:
                deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % node['nePk'])
        
        #Add appliance(s) from test bed
        to_add_apps = [x for x in target_app_node if x['mgmt_addr'] not in current_app_ips]
        if to_add_apps:
            group_id = [x for x in getGmsRestSession(GmsRestURL.GMS_GROUP) if x['subType'] == 3][0]['id']
            for node in to_add_apps:
                data = {"groupId":group_id,"userName":node['login'],"password":node['password'],"IP":node['mgmt_addr'],"webProtocolType":3,"networkRole":"2"}
                postGmsRestSession(GmsRestURL.APPLIANCE_NEW,data)
        
        for i in range(30):
            if not [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['state'] != 1]:
                break
            logger.info("Waiting %d seconds for GMS refreshes the newtork tree.\n" % (i*20))
            time.sleep(20)
        
        postGmsRestSession(GmsRestURL.GMS_BACKUP_CONFIG,{"protocol":3,"hostname":(lab_credentials.get('ip_2727')),"port":22,"directory": "/home/gms/gms","username":"admin","password":lab_credentials.get('lab_password')})
        postGmsRestSession(GmsRestURL.GMS_JOB, {"jobCategory":3,"schedule":{"recurrence":{"yearly":{"type1":{"month":1,"day":1},"occursAt":{"hour":0,"minute":0}}},"effectiveTime":1483228800},"config":"","targetAppliance":{"groupPks":["0.Network"],"nePks":[]}})
        
        logger.info("GMS initialization is finished!")
        return True
    
    def initialize_app_version(self):
        ApMgmGlobals.getApVer()
        logging.info('Appliance version is: ' + ApMgmGlobals.APPLIANCEVERSION)
    
    def initialize_app(self):
        """
        To check the prerequisites in App Mgr before running tests. 
        - If mode is not bridge mode then do not run the following tests
        - Tunnels for all appliances should be up
        """
        self.initialize_app_version()
        self.sps = GmsTestGlobals().getTestbed().SPs()
        para = GmsTestGlobals().getTestbed().testbed['parameters']
        para_keys = [x for x in para if re.findall(r'SP', x)]
        local_remote_ips = [para[x].strip() for x in para_keys]
        spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp_names = [x['name'].upper() for x in self.sps]
        logger.info("APP initialization is in progress...")
        
        #Ensure system mode for all appliances is 'bridge'
        caller = inspect.getframeinfo(inspect.currentframe().f_back)[2]
        if caller == "initialize_dual_router_bridge":
            app_mode = {"A": "router", "B":"bridge"}
            for key,val in list(app_mode.items()):
                curr_sp = [x for x in self.sps if x['name'].upper().endswith(key)][0]
                if getSystemMode(ApplianceSession(curr_sp)) != val:
                    logger.info("APP initialization is failed: appliance %s(%s) is not in '%s' mode!" % (curr_sp['name'].upper(), curr_sp['mgmt_addr'], val))
                    return False
            return True
        elif caller == "initialize_inline_router":
            app_mode = {"A": "router-inline", "B":"router-inline"}
            for key,val in list(app_mode.items()):
                curr_sp = [x for x in self.sps if x['name'].upper().endswith(key)][0]
                if getSystemMode(ApplianceSession(curr_sp)) != val:
                    logger.info("APP initialization is failed: appliance %s(%s) is not in '%s' mode!" % (curr_sp['name'].upper(), curr_sp['mgmt_addr'], val))
                    return False
        elif caller == "initialize_multi_modes":
            app_mode = {"A": "server", "B":"router", "C":"bridge", "D":"router-inline"}
            for key,val in list(app_mode.items()):
                curr_sp = [x for x in self.sps if x['name'].upper().endswith(key)][0]
                if getSystemMode(ApplianceSession(curr_sp)) != val:
                    logger.info("APP initialization is failed: appliance %s(%s) is not in '%s' mode!" % (curr_sp['name'].upper(), curr_sp['mgmt_addr'], val))
                    return False
            return True
        elif caller == "initialize_server":
            app_mode = {"A": "server", "B":"server"}
            for key,val in list(app_mode.items()):
                curr_sp = [x for x in self.sps if x['name'].upper().endswith(key)][0]
                if getSystemMode(ApplianceSession(curr_sp)) != val:
                    logger.info("APP initialization is failed: appliance %s(%s) is not in '%s' mode!" % (curr_sp['name'].upper(), curr_sp['mgmt_addr'], val))
                    return False
        else:
            for i, spsession in enumerate(spsessions):
                if getSystemMode(spsession) != 'bridge':
                    logger.info("APP initialization is failed: appliance %s(%s) is not in 'bridge' mode!" % (self.sps[i]['name'].upper(), self.sps[i]['mgmt_addr']))
                    return False
                
        list(map(lambda x: appliancePostBySp('wizard/markWizardComplete', {}, x), self.sps))
        #Re-configure all tunnels if below situation exists:
        #- Tunnel(s) not exist
        #- Not meet naming convention
        #- All tunnels status is Down       
        if not self.areTunnelsReady(spsessions):
            logger.info("Re-configure tunnels")
            resetTunnel(spsessions, self.sps)
                
        #Wait for tunnels coming up
        if self.areTunnelsUp(spsessions):
            logger.info("APP initialization is finished!")
            return True
        else:
            logger.info("APP initialization is failed: tunnels are not well prepared!")
            return False
    
    def initialize_awa(self):
        self.initialize_app_version()
        list(map(lambda x: appliancePostBySp('wizard/markWizardComplete', {}, x), GmsTestGlobals().getTestbed().SPs()))
    
    def initialize_dual_router_bridge(self):
        #APP
        return self.initialize_app()
    
    def initialize_inline_router(self):
        #APP
        return self.initialize_app()
        
    def initialize_multi_modes(self):
        #APP
        return self.initialize_app()

    def initialize_server(self):
        #APP
        return self.initialize_app()
        
    def initialize_ha(self):
        self.initialize_gms_version()
        self.initialize_app_version()
        para = GmsTestGlobals().getTestbed().testbed['parameters']
        for i in range(30):
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            if not [x for x in appliances if x['state'] != 1]:
                break
            logger.info("Waiting %d seconds for GMS refreshes the newtork tree.\n" % (i*20))
            time.sleep(20)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % a_ne, {"overlaySettings":{"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % c_ne, {"overlaySettings":{"ipsecUdpPort": "10004"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'
        a_deployment['modeIfs'].append({"devNum":"rtr3","ifName":"wan1","applianceIPs":[{"ip":para['vxa1-wan1-ip'],"mask":30,"wanNexthop":para['vxc1-lan1-ip'],"dhcp":False,"lanSide":False,"wanSide":True,"label":"","harden":0,"behindNAT":"none","maxBW":{"outbound":"4000","inbound":"4000"},"haif":True,"vlan":100}],"side":"wan"})
        a_deployment['modeIfs'].append({"devNum":"rtr4","ifName":"wan1","applianceIPs":[{"ip":para['vxa1-lan1-ip'],"mask":30,"wanNexthop":"","dhcp":False,"lanSide":True,"wanSide":False,"label":"","harden":0,"behindNAT":"none","maxBW":{},"haif":True,"vlan":101}],"side":"lan"})
        c_deployment['modeIfs'].append({"devNum":"rtr3","ifName":"wan1","applianceIPs":[{"ip":para['vxc1-wan1-ip'],"mask":30,"wanNexthop":para['vxa1-lan1-ip'],"dhcp":False,"lanSide":False,"wanSide":True,"label":"","harden":0,"behindNAT":"none","maxBW":{"outbound":"4000","inbound":"4000"},"haif":True,"vlan":101}],"side":"wan"})
        c_deployment['modeIfs'].append({"devNum":"rtr4","ifName":"wan1","applianceIPs":[{"ip":para['vxc1-lan1-ip'],"mask":30,"wanNexthop":"","dhcp":False,"lanSide":True,"wanSide":False,"label":"","harden":0,"behindNAT":"none","maxBW":{},"haif":True,"vlan":100}],"side":"lan"})
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {"0":{"appliances":[{"nePk":a_ne,"haIf":"wan1"},{"nePk":c_ne,"haIf":"wan1"}],"subnet":para['ha_subnet']}})
        
    def areTunnelsReady(self, sessions):
        """
        Check if tunnels are ready - all exist, meet naming convention, status not Down(one of them)
        sessions: appliance sessions
        return: True/False
        """
        logger.info("Check if tunnels get ready")
        for i, session in enumerate(sessions):
            tunnel_info = getTunnelInfo(session)
            if not tunnel_info:
                return False
            remote_name = [x for x in self.sp_names if self.sps[i]['name'].upper() != x][0]
            tunnel_name_exp = "gms_" + self.sps[i]['name'].upper() + "_" + remote_name
            if tunnel_info['name'] != tunnel_name_exp:
                return False
        for session in sessions:
            tunnel_info = getTunnelInfo(session)
            if 'Down' not in tunnel_info['Oper']:
                return True
        return False
    
    def areTunnelsUp(self, sessions):
        """
        Check if tunnles' status is Up
        sessions: appliance sessions
        return: True/False
        """
        logger.info("Wait for tunnels coming up")
        for i in range(10):
            time.sleep(5)
            for session in sessions:
                if re.findall(r'Up', getTunnelInfo(session)['Oper']):
                    return True
        return False
