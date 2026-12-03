import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancecli import *
from api.common.appliancerestsession import *
#from api.common.temp_dependency import *
from conftest import assert_equal
from conftest import *
import pprint
import re
import logging

class OSPF_SP_lib(object):
    def __init__(self, sphandle, sps):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sphandle = sphandle
        self.sps = sps
        self.beyond_821x = compareApplianceVersion(self.sphandle, (lab_credentials.get('ip_0368')))
        logging.info("self.beyond_821x: %s" % self.beyond_821x)
        self.configBGPrm = False

    def config_SP_OSPF(self, ospfc, sp_idx=0):
        self.ospfc = ospfc
        for x in self.ospfc:
            x = x.strip()
            self.sphandle.execute(x, timeout=60)

    def configStaticRouteOnSP(self, exp_sn, exp_nh='', adv_sps='enable', adv_bgp='disable', adv_ospf='disable',
                              set_priority=5, set_sp=0):
        subnet_cfg = {
            'exp_sn': exp_sn,
            'exp_nh': exp_nh,
            'adv_sps': adv_sps,
            'adv_bgp': adv_bgp,
            'adv_ospf': adv_ospf,
            'set_sp': set_sp,
            'set_priority': set_priority
        }
        logging.info("Config a static route subnet_cfg: %s" % subnet_cfg)
        subnet_cmd = 'subnet %s' % exp_sn if exp_nh == '' else 'subnet %s nexthop %s' % (exp_sn, exp_nh)
        set_subnet_cmd = [
            'no %s' % subnet_cmd,
            'show subnet configured',
            subnet_cmd
        ]
        self.config_SP_OSPF(set_subnet_cmd)
        if not self.beyond_821x:
            set_subnet_cmd = [
                '%s advertize %s' % (subnet_cmd, adv_sps),
                '%s advertize-bgp %s' % (subnet_cmd, adv_bgp),
                '%s advertize-ospf %s' % (subnet_cmd, adv_ospf)
            ]
            self.config_SP_OSPF(set_subnet_cmd)
        else:
            # config route-map for user subnet
            set_match_str = 'prefix:%s,src_proto:local' % exp_sn
            set_setstr_sps = 'action:permit' if adv_sps == 'enable' else 'action:deny'
            set_setstr_bgp = 'action:permit' if adv_bgp == 'enable' else 'action:deny'
            set_setstr_ospf = 'action:permit' if adv_ospf == 'enable' else 'action:deny'
            set_subnet_cmd = [
                # subnet shared
                'rtmap custom_rtmap_to_subsh %s match matchstr %s' % (set_priority, set_match_str),
                'rtmap custom_rtmap_to_subsh %s set setstr %s' % (set_priority, set_setstr_sps),
                # ospf
                'rtmap custom_rtmap_to_ospf %s match matchstr %s' % (set_priority, set_match_str),
                'rtmap custom_rtmap_to_ospf %s set setstr %s' % (set_priority, set_setstr_ospf)
            ]
            self.config_SP_OSPF(set_subnet_cmd)
            # set bgp outbound route-map rule for user route
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[set_sp])
            logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
            for key in rtmap_outbound:
                if str(key).endswith('_out'):
                    rtmap_outbound[str(key)]["prio"][str(set_priority)] = {
                        "gms_marked": False,
                        "enabled": True,
                        "comment": "",
                        "match": {
                            "prefix": exp_sn,
                            "src_proto": "local"
                        },
                        "set": {
                            "action": "permit" if adv_bgp == "enable" else "deny"
                        }
                    }
            logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[set_sp])
            logging.info("ret_bgp_out: %s" % ret_bgp_out)
            time.sleep(5)

    def configRouteMapOnSP(self, nbr_ip, sp_idx=0, nbr_type='branch'):
        if self.beyond_821x:
            # use REST API to config route-map
            # inbound
            nbr_rtmap_in = "bgp_%s_in" % str(nbr_ip).strip().replace('.', '')
            rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
            logging.info("rtmap_inbound(before): %s" % rtmap_inbound)
            rtmap_inbound[str(nbr_rtmap_in)] = {
                "map_type": "bgp-inbound",
                "prio": {
                    "10": {
                        "gms_marked": False,
                        "enabled": True,
                        "comment": "",
                        "match": {
                            "src_proto": "bgp"
                        },
                        "set": {
                            "action": "permit"
                        }
                    }
                }
            }
            logging.info("rtmap_inbound(after): %s" % rtmap_inbound)
            ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
            logging.info("ret_bgp_in: %s" % ret_bgp_in)
            time.sleep(5)
            # outbound
            nbr_rtmap_out = "bgp_%s_out" % str(nbr_ip).strip().replace('.', '')
            rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
            logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
            if nbr_rtmap_out not in rtmap_outbound:
                rtmap_outbound[str(nbr_rtmap_out)] = {
                    "map_type": "bgp-outbound",
                    "prio": {}
                }
            # add a custom route-map with 5 rules to permit all type of routes
            src_proto_list = ['local', 'subshare', 'bgp', 'ospf', 'ss-bgp', 'ss-ospf']
            set_action_list = ['permit', 'permit', 'permit', 'permit', 'permit', 'permit']
            if nbr_type == 'pe-router':
                set_action_list = ['permit', 'deny', 'permit', 'permit', 'deny', 'deny']
            for num, rule_proto in enumerate(src_proto_list):
                rule_pri = (num + 1) * 10
                rtmap_outbound[str(nbr_rtmap_out)]["prio"][str(rule_pri)] = {
                    "gms_marked": False, "enabled": True, "comment": "",
                    "match": {"src_proto": str(rule_proto)},
                    "set": {"action": set_action_list[num]}
                }
            logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
            ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
            logging.info("ret_bgp_out: %s" % ret_bgp_out)
            time.sleep(5)
            # config bgp peer inbound/outbound route map
            self.sphandle.execute("bgp neighbor %s route-map %s inbound" % (nbr_ip, nbr_rtmap_in), timeout=60)
            self.sphandle.execute("bgp neighbor %s route-map %s outbound" % (nbr_ip, nbr_rtmap_out), timeout=60)
            logging.info("nbr_rtmap_in: %s" % nbr_rtmap_in)
            logging.info("nbr_rtmap_out: %s" % nbr_rtmap_out)

    def configBGPOutboundRouteMapOnSP(self, set_sp=0, src_proto='local', set_action='deny', prefix=''):
        # set bgp outbound route-map rule
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[set_sp])
        logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
        for key in rtmap_outbound:
            if str(key).endswith('_out'):
                for num in rtmap_outbound[str(key)]["prio"]:
                    if rtmap_outbound[str(key)]["prio"][str(num)]["match"]["src_proto"] == src_proto:
                        if prefix != '':
                            rtmap_outbound[str(key)]["prio"]["1"] = {
                                "gms_marked": False,
                                "enabled": True,
                                "comment": "",
                                "match": {
                                    "prefix": str(prefix),
                                    "src_proto": str(src_proto)
                                },
                                "set": {
                                    "action": str(set_action)
                                }
                            }
                        else:
                            rtmap_outbound[str(key)]["prio"][str(num)]["set"]["action"] = set_action
        logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[set_sp])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def cleanupCustomBGPOutboundRouteMapOnSP(self, set_sp=0):
        # set bgp outbound route-map rule
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[set_sp])
        logging.info("rtmap_outbound(before): %s" % rtmap_outbound)
        bgp_pop = []
        for key in rtmap_outbound:
            if str(key).endswith('_out'):
                bgp_pop.append(str(key))
        for key in bgp_pop:
            rtmap_outbound.pop(str(key))
        logging.info("rtmap_outbound(after): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[set_sp])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def resetAdminDistance(self):
        logging.info("Reset Admin Distance")
        default_admin_distance = [
            'system admin-distance local 1',
            'system admin-distance subnet-shared 10',
            'system admin-distance remote-bgp 20',
            'system admin-distance remote-ospf 20',
            'system admin-distance ospf 20',
            'system admin-distance ibgp 20',
            'system admin-distance ebgp 25'
        ]
        self.config_SP_OSPF(default_admin_distance)

    def resetSystemRedistribution(self, set_sp=0):
        logging.info("Reset System Redistribution")
        if self.beyond_821x:
            # custom_rtmap_to_subsh permit all
            internal_set_cmd = "internal set modify - /cn/routing/rtmap/config/map/%s/map_type value string %s"
            custom_rtmap_to_subsh = [
                'no rtmap custom_rtmap_to_subsh',
                internal_set_cmd % ('custom_rtmap_to_subsh', 'subshare-out'),
                'rtmap custom_rtmap_to_subsh 10 comment ""',
                'rtmap custom_rtmap_to_subsh 10 enable',
                'rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_subsh 10 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 20 comment ""',
                'rtmap custom_rtmap_to_subsh 20 enable',
                'rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 comment ""',
                'rtmap custom_rtmap_to_subsh 30 enable',
                'rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'system auto-subnet route-map custom_rtmap_to_subsh outbound'
            ]
            self.config_SP_OSPF(custom_rtmap_to_subsh)
            # custom_rtmap_to_ospf deny bgp
            self.custom_rtmap_to_ospf = [
                'no rtmap custom_rtmap_to_ospf',
                internal_set_cmd % ('custom_rtmap_to_ospf', 'ospf-out'),
                'rtmap custom_rtmap_to_ospf 10 comment ""',
                'rtmap custom_rtmap_to_ospf 10 enable',
                'rtmap custom_rtmap_to_ospf 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_ospf 10 set setstr ospf_rtype:1,metric:51,action:permit',
                'rtmap custom_rtmap_to_ospf 20 comment ""',
                'rtmap custom_rtmap_to_ospf 20 enable',
                'rtmap custom_rtmap_to_ospf 20 match matchstr src_proto:subshare',
                'rtmap custom_rtmap_to_ospf 20 set setstr ospf_rtype:1,metric:52,action:permit',
                'rtmap custom_rtmap_to_ospf 30 comment ""',
                'rtmap custom_rtmap_to_ospf 30 enable',
                'rtmap custom_rtmap_to_ospf 30 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_ospf 30 set setstr ospf_rtype:1,metric:53,action:deny',
                'ospf redistribute route-map custom_rtmap_to_ospf outbound'
            ]
            self.config_SP_OSPF(custom_rtmap_to_subsh)
            # custom bgp outbound route-map deny ospf
            self.configBGPOutboundRouteMapOnSP(set_sp, src_proto='ospf', set_action='deny')
            self.configBGPOutboundRouteMapOnSP(set_sp, src_proto='ss-ospf', set_action='deny')
        else:
            sr_cmd = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.config_SP_OSPF(sr_cmd)

    def getOSPFNeighbor_Info(self):
        z=0
        flag1=0
        self.neiDict={}
        while z <=10:  
            print('VALUE of z: %s' % z)
            time.sleep(10)
            self.out1 = self.sphandle.execute('show ospf neighbor')
            m1=re.search(r'Number of neighbors:', self.out1)
            if m1 != None:
                flag1=1                
                break
            z= z+1
            
        if flag1==0:
            self.step.genInfo("    ******************************************************    ")
            self.step.genInfo(" == SP OSPF neighbor is not there, tried 10 times already. == ")
            assert_equal(flag1,1)
        self.out1 = self.sphandle.execute('show ospf neighbor')
        self.out2=self.out1.split('\n')            
        for x in self.out2:
            m1=re.search("Number of neighbors:\s(\d+)",x)
            if m1 != None:
                self.numNeighbor=m1.group(1)
                self.neiDict['Number_of_Neighbors']=self.numNeighbor
                break   
        y=0
        for x in self.out2:
            m2=re.search("Neighbor Router ID\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Neighbor_Router_Id_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Priority\s+:\s(\d+)", x)
            if m2 != None:
                self.neiDict[('Priority_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Admin Status\s+:\s(\w+\s\w+)",x)
            if m2 != None:
                self.neiDict[('Admin_Status_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor State\s+:\s(\w+)", x)
            if m2 != None:
                self.neiDict[('Neighbor_State_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor Operation Status\s+:\s(\w+.*)", x)
            if m2 != None:
                a1 = m2.group(1).replace("\r", "")
                self.step.genInfo(a1)
                #self.neiDict[('Neighbor_Operation_Status_%s' % y)]=m2.group(1)
                self.neiDict[('Neighbor_Operation_Status_%s' % y)]=a1
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Area\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Area_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Dead Time\s+:\s(\d+)", x)
            if m2 != None:
                self.neiDict[('DeadTIme_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Neighbor IP Addr\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Neighbor_IP_Addr_%s' % y)]= m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Local Interface IP Addr\s+:\s(\d+.\d+.\d+.\d+)",x)
            if m2 != None:
                self.neiDict[('Local_interface_IP_Addr_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Hello Suppressed\s+:\s(\d+)",x)
            if m2 != None:
                self.neiDict[('Hello_Suppressed_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Num Neighbor Events\s+:\s(\d+)",x)
            if m2 != None:
                self.neiDict[('Num_Neighbor_Events_%s' % y)]=m2.group(1)
                y+=1
        y=0
        for x in self.out2:
            m2=re.search("Designated router state\s+:\s([a-zA-Z ]+)",x)
            if m2 != None:
                self.neiDict[('Designated_router_state_%s' % y)]=m2.group(1)
                y+=1
                
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.neiDict)

        return self.neiDict

    def ChkOSPFNeighbor_State(self, neiDict, ipaddr):
        self.ipaddr=ipaddr  
        self.neiDict=neiDict
        self.found=0         
        for k, v in list(self.neiDict.items()):
            if v == self.ipaddr:
                self.name=k
                self.found=1
            if self.found==1:
                break                    
        if self.found == 1:
            m1=re.search('Neighbor_Router_Id_(\d+)',self.name)
            if m1 != None:
                self.recnum=m1.group(1)
                for k, v in list(self.neiDict.items()):
                    if k == ('Neighbor_Operation_Status_%s' % self.recnum):
                        if v == 'Up':
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ESTABLISHED, UP, ADMIN UP == " % self.ipaddr)
                            self.isup='yes'    
        else:
            self.step.genInfo(" == OSPF NEIGHBOR %s IS NOT ESTABLISHED == " % self.ipaddr)    
            self.isup='no'         
        return self.isup

    def ChkOSPFNeighbor_State_Loop(self, ipaddr):
        flag='no'
        count=0
        while count <= 30:
            self.step.genInfo("count value: %s" % count)
            time.sleep(5)
            self.out1=self.getOSPFNeighbor_Info()
            #self.step.genInfo(" =================================== ")
            #self.step.genInfo(json.dumps(self.out1, indent=4))
            #self.step.genInfo(" =================================== ")
            #flag=self.ChkOSPFNeighbor_State(self.out1, ipaddr)
            #flag=self.ChkOSPFNeighbor_State1(self.out1, ipaddr)
            flag=self.ChkOSPFNeighbor_State2(self.out1, ipaddr)
            if flag == 'yes':
                return flag
            count += 1  
        return flag

    def ChkOSPFNeighbor_State1(self, neiDict, ipaddr):
        self.ipaddr=ipaddr  
        self.neiDict=neiDict
        self.step.genInfo(json.dumps(self.neiDict, indent = 4))
        self.found=0   
        self.isup = self.isup1 = self.isup2 = 'no'          
        for k, v in list(self.neiDict.items()):
            if v == self.ipaddr:
                self.name=k
                self.found=1
            if self.found==1:
                break  
        if self.found == 1:
            #self.step.genInfo("self.found: %s" % self.found)
            #self.step.genInfo("self.name: %s" % self.name)        
            m1=re.search('Neighbor_Router_Id_(\d+)',self.name)
            if m1 != None:
                self.recnum=m1.group(1)
                #self.step.genInfo("self.recnum: %s" % self.recnum)
                for k, v in list(self.neiDict.items()):
                    if k == ('Neighbor_Operation_Status_%s' % self.recnum):
                        if v == 'Full':
                            #self.step.genInfo("v : %s" % v)
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ESTABLISHED == " % self.ipaddr)
                            self.isup1='yes' 
                        else:
                            self.isup1 = 'no'                        
                    if k == ('Neighbor_State_%s' % self.recnum):   
                        if v == 'Up':
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ADMIN UP == " % self.ipaddr)
                            self.isup2='yes' 
                        else:
                            self.isup2 = 'no'                        
        else:
            self.step.genInfo(" == Can Not find %s in show ospf neighbor output == " % self.ipaddr)    
            return self.isup
        self.step.genInfo("  self.isup: %s, self.isup1: %s, self.isup2: %s" % (self.isup, self.isup1, self.isup2))            
        if self.isup1 == 'no' or self.isup2 == 'no':     
            self.step.genInfo(" == OSPF Neighbor %s is not established or admin down ==" % self.ipaddr)        
            return self.isup   
        if self.isup1 == 'yes' and self.isup2 == 'yes':
            flagok = 'yes'
            return flagok

    def ChkOSPFNeighbor_State2(self, neiDict, ipaddr):
        self.ipaddr=ipaddr  
        self.neiDict=neiDict
        self.step.genInfo(json.dumps(self.neiDict, indent = 4))
        self.found=0   
        self.isup = self.isup1 = self.isup2 = 'no'          
        for k, v in list(self.neiDict.items()):
            if v == self.ipaddr:
                self.name=k
                self.found=1
            if self.found==1:
                break  
        if self.found == 1:
            self.step.genInfo("self.found: %s" % self.found)
            self.step.genInfo("self.name: %s" % self.name)        
            m1=re.search('Neighbor_Router_Id_(\d+)',self.name)
            if m1 != None:
                self.recnum=m1.group(1)
                self.step.genInfo("self.recnum: %s" % self.recnum)
                self.va1 = self.neiDict['Designated_router_state_%s' % self.recnum]
                self.step.genInfo(' VALUE of self.neiDict Designated_router_state_%s : %s' % (self.recnum, self.va1))
                if self.va1 == "DROther":
                    self.va2 = self.neiDict['Neighbor_Operation_Status_%s' % self.recnum] 
                    self.va3 = self.neiDict['Neighbor_State_%s' % self.recnum]   
                    if self.va3 == 'Up':                    
                        if self.va2 == "Full" or self.va2 == "Two Way":
                            self.step.genInfo(" == OSPF DRother can be 2 Way or Full . == ")   
                            flagok = 'yes'
                            return flagok    
                        else:
                            return self.isup
                    else:
                        return self.isup
                
                for k, v in list(self.neiDict.items()):

                    if k == ('Neighbor_Operation_Status_%s' % self.recnum):
                        if v == 'Full':
                            #self.step.genInfo("v : %s" % v)
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ESTABLISHED == " % self.ipaddr)
                            self.isup1='yes' 
                        else:
                            self.isup1 = 'no'                        
                    if k == ('Neighbor_State_%s' % self.recnum):   
                        if v == 'Up':
                            self.step.genInfo(" == OSPF NEIGHBOR %s IS ADMIN UP == " % self.ipaddr)
                            self.isup2='yes' 
                        else:
                            self.isup2 = 'no'  

            else:
                self.step.genInfo(" == Can Not find %s in show ospf neighbor output == " % self.ipaddr)    
                return self.isup            
        else:
            self.step.genInfo(" == Can Not find %s in show ospf neighbor output == " % self.ipaddr)    
            return self.isup
        self.step.genInfo("  self.isup: %s, self.isup1: %s, self.isup2: %s" % (self.isup, self.isup1, self.isup2))            
        if self.isup1 == 'no' or self.isup2 == 'no':     
            self.step.genInfo(" == OSPF Neighbor %s is not established or admin down ==" % self.ipaddr)        
            return self.isup   
        if self.isup1 == 'yes' and self.isup2 == 'yes':
            flagok = 'yes'
            return flagok

    def ChkOSPFNeighbor_State_Loop2(self, sleeptime, ipaddr):
        flag='no'
        count=0
        while count <= 30:
            self.step.genInfo("Here loop2 func count value: %s" % count)
            time.sleep(sleeptime)
            self.out1=self.getOSPFNeighbor_Info()
            self.step.genInfo("self.out1: %s" % self.out1)
            flag=self.ChkOSPFNeighbor_State1(self.out1, ipaddr)
            self.step.genInfo("flag in loop2 return from State1 : %s" % flag)
            if flag == 'yes':
                return flag
            count += 1  
        return flag

    def getRTMTable(self):
        time.sleep(15)
        rdict={}
        self.out1 = self.sphandle.execute('show rtm rib')
        print("\n\n\n")
        self.out2=self.out1.split('\n')
        for x in self.out2:
            m1=re.search(r"RTM RIB Table:\s(\d+)\s",x)
            if m1 != None:
                troute=m1.group(1)
                rdict['RTMTotalNumber']= m1.group(1)
                break
        y=0
        for z in range(3,len(self.out2)):
            m1=re.search(r'\d+.\d+.\d+.\d+\/\d+', self.out2[z])
            rdict[y]={}
            if m1 != None:
                rdict[y]={'IP': m1.group()}
                aa1=self.out2[z].split()
                rdict[y].update({'NextHop': aa1[1]})
                rdict[y].update({'Metic_Dist': aa1[2]})
                rdict[y].update({'RouteType': aa1[3]})
                rdict[y].update({'PathType': aa1[4:6]})
                rdict[y].update({'IfcIdx': aa1[-1]})
                y+=1

        self.step.genInfo(json.dumps(rdict, indent=4))
        #pp=pprint.PrettyPrinter(indent=4)
        #pp.pprint(rdict)

    def getSubnetTable(self):
        time.sleep(15)
        self.a = self.sphandle.execute('show subnet')
        print("\n\n\n")
        self.a1=self.a.split('\n')
        subnetDict={}
        for x in self.a1:
            m1=re.search(r'Route Table:\s(\d+)\/', x)
            if m1 != None:
                subnetDict['RouteTotalNumber']=m1.group(1)
                break
        y=0
        for x in range(4,len(self.a1)):
            m1=re.search(r'\d+.\d+.\d+.\d+\/\d+',self.a1[x])
            subnetDict[y]={}
            if m1 != None:
                subnetDict[y].update({'IP': m1.group()})
                aa1=self.a1[x].split()
                #self.step.genInfo("x,aa1: %s,%s" % (x, aa1))
                if len(aa1) == 7:
                    subnetDict[y].update({'Metric': aa1[1]})
                    subnetDict[y].update({'PeerID': aa1[2]})
                    subnetDict[y].update({'SAAS': aa1[3]})
                    subnetDict[y].update({'Community': aa1[4]})
                    subnetDict[y].update({'AS_Path': aa1[5]})
                    subnetDict[y].update({'Details_A': aa1[-1]})
                elif len(aa1) == 8:
                    subnetDict[y].update({'Metric': aa1[1]})
                    subnetDict[y].update({'PeerID': aa1[2]})
                    subnetDict[y].update({'SAAS': aa1[3]})
                    subnetDict[y].update({'Community': aa1[4]})
                    subnetDict[y].update({'AS_Path': aa1[5]})
                    subnetDict[y].update({'Details_A': aa1[-2]})
                    subnetDict[y].update({'Details_B': aa1[-1]})  
                elif len(aa1) == 9:
                    subnetDict[y].update({'NextHop': aa1[1]}) 
                    subnetDict[y].update({'Metric': aa1[2]})
                    subnetDict[y].update({'PeerID': aa1[3]})
                    subnetDict[y].update({'SAAS': aa1[4]})
                    subnetDict[y].update({'Community': aa1[5]})
                    subnetDict[y].update({'AS_Path': aa1[6]})
                    subnetDict[y].update({'Details_A': aa1[-2]})
                    subnetDict[y].update({'Details_B': aa1[-1]})
                elif len(aa1) == 10:
                    subnetDict[y].update({'NextHop': aa1[1]}) 
                    subnetDict[y].update({'Metric': aa1[2]})
                    subnetDict[y].update({'PeerID': aa1[3]})
                    subnetDict[y].update({'SAAS': aa1[4]})
                    subnetDict[y].update({'Community': aa1[5]})
                    subnetDict[y].update({'AS_Path': aa1[6]})
                    subnetDict[y].update({'Details_A': aa1[7:9]})
                    subnetDict[y].update({'Details_B': aa1[-1]})      
                y+=1
                #self.step.genInfo("subnetDict: %s" % subnetDict)
        
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(subnetDict)
        return subnetDict

    def SPNetwork(self, netname):
        self.netname = netname
        m1=re.search(r'\d+.\d+.\d+', self.netname)
        if m1 != None:
            self.aname=m1.group()
            self.aname_zero=self.aname+'.0' 
        return self.aname, self.aname_zero

    def ChkTag(self, ipa):
        self.ipa=ipa
        print('self.ipa : %s' % self.ipa)
        self.a = self.sphandle.execute('internal query get - /cn/tunneld/subnet/state/all')
        print("\n\n\n")
        self.a1=self.a.split('\n')
        chktagD={} 
        for x in self.a1:
            m=re.search(r'\d\|\d+\|(\d+\.\d+\.\d+\.\d+\/\d+)\|', x)
            if m != None:
                self.step.genInfo( m.group(1))
                if m.group(1) == self.ipa:
                    self.step.genInfo( x )
                    bb1=x.split('|')
                    self.step.genInfo(bb1)

                    currentVersion = self.getCurrentVersion(self.sphandle)
                    # self.step.genInfo("currentVersion:%s" % currentVersion)
                    if currentVersion.startswith("8.1.7"):
                        self.step.genInfo(bb1[-1])
                        bb2 = bb1[-1].replace('\\r', '')
                    elif currentVersion.startswith("8.1.9"):
                        self.step.genInfo(bb1[-3])
                        bb2 = bb1[-3].replace('\\r', '')
                    elif currentVersion.startswith("9.0"):
                        self.step.genInfo(bb1[-8])
                        bb2 = bb1[-8].replace('\\r', '')
                    elif currentVersion.startswith("9.4"):
                        self.step.genInfo(bb1[-12])
                        bb2 = bb1[-12].replace('\\r', '')
                    elif currentVersion.startswith("9.5"):
                        self.step.genInfo(bb1[-14])
                        bb2 = bb1[-14].replace('\\r', '')
                    elif currentVersion.startswith("9.6"):
                        self.step.genInfo(bb1[-16])
                        bb2 = bb1[-16].replace('\\r', '')
                    elif currentVersion.startswith("9."):
                        self.step.genInfo(bb1[-16])
                        bb2 = bb1[-16].replace('\\r', '')
                    elif currentVersion.startswith((("0.0.0.0"))):
                        self.step.genInfo(bb1[-16])
                        bb2 = bb1[-16].replace('\\r', '')
                    else:
                        self.step.genInfo(bb1[-5])
                        bb2 = bb1[-5].replace('\\r', '')
                    return bb2
        return 0

    def getCurrentVersion(self, session):
        """
        Get current appliance version.
        """
        response = session.execute("show version")
        version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def SPRoute(self, ipaddr):
        time.sleep(15)
        flag1=count=0
        self.ipa=ipaddr       
        while count <= 10:
            time.sleep(10)
            self.step.genInfo( " COUNT : %s" % count )
            self.subd=self.getSubnetTable()            
            num=self.subd['RouteTotalNumber']              
            print(num)     
            for y in range(int(num)):
                if self.subd[y]['IP'] == self.ipa:
                    self.step.genInfo('== Found %s in SP1 subnet table ==' % self.ipa)
                    flag1=1
                    return flag1        
            count+=1
        return flag1

    def Show_Subnet_Dump(self, ipadd, exp_cnt=1, countPerSec=False):
        if countPerSec:
            found = 0
            self.a = self.sphandle.execute('show subnet dump')
            print("\n\n\n")
            subnetDict = {}
            self.a1 = self.a.split('\n')
            if len(self.a1) < 5:
                self.step.genInfo(" NO route ")
                return subnetDict
            else:
                subnetDict = {}
                for x in self.a1:
                    self.step.genInfo(x)
                    self.b1 = x.split()
                    self.step.genInfo(self.b1)
                    if self.b1[0] == ipadd:
                        self.step.genInfo('match')
                        found = 1
                        return found
                    else:
                        self.step.genInfo(' not match')
            return found
        else:
            self.step.genInfo('Check and verify expected route [%s] count should be: %s' % (ipadd, exp_cnt))
            act_cnt = 0
            applianceCliToShell(self.sphandle)
            for num in range(1, 21):
                ret_cnt = self.sphandle.execute("sc show subnet dump | grep '%s' | wc -l" % ipadd)
                act_cnt = int(ret_cnt)
                self.step.genInfo('Loop: %s, act_cnt: %s' % (num, act_cnt))
                if (act_cnt >= 1 and int(exp_cnt) == 1) or (act_cnt == 0 and int(exp_cnt) == 0):
                    act_cnt = int(exp_cnt)
                    break
                else:
                    time.sleep(15)
            applianceShellToCli(self.sphandle)
            return act_cnt

    def getBGPInfo(self):
        self.a = self.sphandle.execute('show bgp neighbor', timeout=180)   
        out2=self.a.split('\n')
        self.step.genInfo("\n")
        out2=out2[2:]
        bgpD={}
        time.sleep(10)
        for x in out2:
            m1=re.search(r'BGP Neighbor Table:\s(\d+)', x)
            if m1 != None:
                total=m1.group(1)
                bgpD['BGP_Total_Neighbors']=m1.group(1)
                break
        print('\n\n')
        y=0
        for x in range(int(len(out2))):
            m1=re.search(r'\d+.\d+.\d+.\d+', out2[x])
            m2=re.search(r'Configured local IP', out2[x])
            bgpD[y]={}
            if m1 != None and m2 == None:
                self.step.genInfo("Here m1.group: %s" % m1.group())
                #self.step.genInfo(" +++++++++++++++++ ")
                aa1=out2[x].split()
                #self.step.genInfo( " ==============  ")
                self.step.genInfo(json.dumps(aa1, indent=4))
                bgpD[y].update({'Local_IP': aa1[0]})
                bgpD[y].update({'Nbr_IP': aa1[1]})
                bgpD[y].update({'Router_ID': aa1[2]})
                bgpD[y].update({'ASN': aa1[3]})
                bgpD[y].update({'Status': aa1[4]})
                y+=1
     
        self.step.genInfo(" *********************** ")
        self.step.genInfo(json.dumps(bgpD, indent=4))            
        return bgpD

    def ChkBGPStateShell(self, ipa):
        bgp_state_changed = 0
        #applianceCliToShell(self.spsessions[0])
        applianceCliToShell(self.sphandle)
        for num in range(1, 31):
            #ret_ss = self.spsessions[0].execute("sc sh bgp neighbors | grep '%s' | grep Established | wc -l" % ipa)
            #ret_ss = self.sphandle.execute("sc sh bgp neighbors | grep '%s' | grep Established | wc -l" % ipa)
            ret_ss = self.sphandle.execute("sc sh bgp neighbors | grep '%s' | grep Established" % ipa)
            self.step.genInfo(ret_ss)
            self.lg = len(ret_ss)
            self.step.genInfo("Long: %s" % self.lg)
            
            #if int(ret_ss) == 1:
            if self.lg != 0:
                bgp_state_changed = 1
                break
            else:
                time.sleep(10)
        #applianceShellToCli(self.spsessions[0])
        applianceShellToCli(self.sphandle)
        self.step.genInfo("bgp_state_changed: %s" % bgp_state_changed)   
        return bgp_state_changed

    def ChkBGPState(self, ipa):
        self.ipa=ipa
        flag1=count=0
        self.bgpd2 = {}
        while count <= 12:
            time.sleep(10)
            self.bgpd=self.getBGPInfo()
            if len(self.bgpd) == 0:
                count +=1
            else:
                num=len(self.bgpd)
                self.step.genInfo("Total elements: %s" % num)   
                for y in range(int(num-1)):
                    
                    self.step.genInfo(" The len: %s" % len(self.bgpd[y]))
                    if len(self.bgpd[y]) != 0:
                        if "Nbr_IP" in self.bgpd[y]:
                            self.step.genInfo(json.dumps(self.bgpd[y], indent = 4))
                            if self.bgpd[y]['Nbr_IP'] == self.ipa:
                                if self.bgpd[y]['Status'] == 'Established':
                                    self.step.genInfo('== BGP %s is established ==' % self.ipa)
                                    flag1=1
                                    return flag1
                                else:
                                    self.step.genInfo(" Not established. ")
                            else:
                                pass
                        else:
                            pass
                    else:
                        pass
                count+=1
        return flag1

    def verifyBGPPeerState(self, nbr_ip, exp_status='Established'):
        self.step.genInfo("Check and verify BGP Peer [%s] status should be expected: %s" % (nbr_ip, exp_status))
        applianceCliToShell(self.sphandle)
        for num in range(1, 20):
            self.step.genInfo("Loop: %s" % num)
            # MUST run a 'sh bgp summary' before 'sh bgp neighbors', otherwise will return nothing
            if num == 1:
                self.sphandle.execute("sc show bgp summary | grep 'BGP Activation status'", timeout=90)
                time.sleep(15)
            # [Local IP, Nbr IP, Router ID, ASN, State]
            ret_output = self.sphandle.execute("sc show bgp neighbors | grep %s" % nbr_ip, timeout=90)
            # self.step.genInfo("ret_output: %s" % ret_output)
            if str(exp_status) in str(ret_output).strip():
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.sphandle)
        self.step.genInfo("ret_output: %s" % ret_output)
        # Idle, Connect, Active, OpenSent, OpenConfirm, Established
        nbr_data = str(ret_output).strip().split()
        # ['<redacted-ip>', '<redacted-ip>', '<redacted-ip>', '302', 'Established']
        # ['0.0.0.0', '<redacted-ip>', '<redacted-ip>', '302', 'Admin', 'Down']
        nbr_state = nbr_data[-1] if len(nbr_data) == 5 else str(nbr_data[-2] + " " + nbr_data[-1])
        self.step.genInfo("nbr_ip: %s, nbr_state: %s, exp_state: %s" % (nbr_ip, nbr_state, exp_status))
        return 1 if str(nbr_state).strip() == str(exp_status).strip() else 0

    def ChkBGPState1(self, ipa):
        self.ipa=ipa
        flag1=count=0
        self.bgpd2 = {}
        while count <= 12:
            time.sleep(5)
            self.bgpd=self.getBGPInfo()
            if len(self.bgpd) == 0:
                count +=1
            else:
                num=len(self.bgpd)           
                self.step.genInfo("Total elements: %s" % num)   
                for y in range(int(num-1)):
                    
                    self.step.genInfo(" The len: %s" % len(self.bgpd[y]))
                    if len(self.bgpd[y]) != 0:
                        if "Nbr_IP" in self.bgpd[y]:
                            self.step.genInfo(json.dumps(self.bgpd[y], indent = 4))
                            if self.bgpd[y]['Nbr_IP'] == self.ipa:
                                if self.bgpd[y]['Status'] == 'Established':
                                    self.step.genInfo('== BGP %s is established ==' % self.ipa)
                                    flag1=1
                                    return flag1  
                                else:
                                    self.step.genInfo(" Not established. ")
                            
                            else:
                                pass
                        else:
                            pass
                    else:
                        pass
                count+=1 
                self.step.genInfo("The count: %s" % count)
        return flag1

    def ChkTunnelOper(self, Tname):
        self.Tname=Tname
        flag='down'
        self.a = self.sphandle.execute('show tunnel %s' % self.Tname)   
        out2=self.a.split('\n')
        self.step.genInfo(out2)
        for x in out2:
            m=re.search(r'Oper:\s+(Up -)', x)
            if m != None:
                print(m.group(1))
                flag='Up'
                return flag
        return flag

    def LoopChkTunnelOper(self, Tname):
        self.Tname=Tname
        isup='down'
        count=0
        while count <= 5:
            time.sleep(10)
            isup=self.ChkTunnelOper(self.Tname)
            if isup == "Up":
                return isup
            count+=1
        return isup

    def showVersion(self):
        out1=self.sphandle.execute('show version')
        return out1

    def rebootSP(self):
        self.sphandle.execute('config t')
        self.sphandle.execute('reboot')
        time.sleep(120)
        self.sphandle.close()

    def ospfAdmin(self, intf='lan0'):
        self.showospf={}
        self.out1 = self.sphandle.execute('show ospf') 
        self.out2=self.out1.split('\n')
        self.out3=[]
        total=len(self.out2)
        for x in range(total):
            y=self.out2[x].replace('\r','')
            self.step.genInfo(y)
            self.out3.append(y)            
        for x in range(total):
            m1=re.search("OSPF Interface %s" % intf,self.out3[x])            
            if m1 != None:
                self.step.genInfo("here is the first: %s" % m1.group())
                m2=re.search("Admin Enabled\s+:\s(\w+)", self.out3[x+1])
                self.step.genInfo("here is the second: %s" % m2.group(1))
                self.showospf['Admin_Enabled']=m2.group(1)
                m3=re.search("Area\s+:\s(\d+\.\d+\.\d+.\d+)", self.out3[x+2])
                self.showospf['Area']=m3.group(1)
                m4=re.search("Cost\s+:\s(\d+)", self.out3[x+3])
                self.showospf['Cost']=m4.group(1)
                m5=re.search("Priority \(configured\)\s+:\s(\d+)", self.out3[x+4])
                self.showospf['Priority_Configured']=m5.group(1)
                m6=re.search("Comment\s+:(.*)", self.out3[x+5])               
                self.showospf['Comment']=m6.group(1)
                #self.get.genInfo('out3[x+5] : %s' % 
                m7=re.search("Retransmit Interval\s+:\s(\d+\s\w+)", self.out3[x+6])
                self.showospf['Retransmit_Interval']=m7.group(1)
                m8=re.search("Transmit Delay\s+:\s(\d+\s\w+)", self.out3[x+7])
                self.showospf['Transmit_Delay']=m8.group(1)
                m9=re.search("Hello Interval\s+:\s(\d+\s\w+)", self.out3[x+8])
                self.showospf['Hello_Interval']=m9.group(1)
                m10=re.search("Dead Interval\s+:\s(\d+\s\w+)", self.out3[x+9])
                self.showospf['Dead_Interval']=m10.group(1)
                m11=re.search("Authentication Key\s+:\s(.*)", self.out3[x+10])
                self.showospf['Authentication_Key']=m11.group(1)
                               
        self.step.genInfo(self.showospf)        
        return self.showospf

    def no_ospf_neighbor(self):
        flag=0
        for x in range(10):
            time.sleep(6)
            self.out1 = self.sphandle.execute('show ospf neighbor')
            m1=re.search('Number of neighbors:', self.out1)
            if m1 == None: 
                flag=0
                self.step.genInfo('INSIDE   :%s' % flag)
                return flag
            else:
                flag = 1        
        self.step.genInfo('Loop 10 times, the ospf neighbor is still there and up after shutdown cisco ospf.' % flag)
        return flag 

    def show_ospf_summary(self):
        v1 = 'notfound'
        self.out1 = self.sphandle.execute('show ospf summary')
        tmp = self.out1.split("\r\n")
        #tmp[4].startswith("PM Opaque LSA enabled")
        m1 = None
        m2 = None
        for check in tmp:
            if check.startswith("PM Opaque LSA enabled"):
                m1 = check.endswith("false")
                m2 = check.endswith("true")
        if m1:
            self.step.genInfo(" The SP OSPF opaque state is Disabled. ")
            return "false"
        elif m2:
            self.step.genInfo(" The SP OSPF opaque state is Enabled. ")
            return "true"
        else:
            self.step.genInfo(" Either not found -PM Opaque LSA enabled- or the status is other then false and true. ")
            return v1

    def internal_subtable_ipv4_2(self):
        flag = 0
        self.ar1 = self.out3 = []
        for z in range(3):
            time.sleep(3)
            self.out1 = self.sphandle.execute('show overlay-common internal-subnets')
            self.out2 = self.out1.split('\n')
            #self.step.genInfo(self.out2)
            
            total=len(self.out2)
            for a in range(total):
                b1=self.out2[a].replace('\r','')
                self.out3.append(b1)
            #self.step.genInfo(" ========================== ")
            #self.step.genInfo(self.out3)
            #self.step.genInfo(" ========================== ")
            for x in range(total):
                m = re.search(r'Internal IPv4 subnets:', self.out3[x])
                #self.step.genInfo(self.out3[x])
                if m != None:
                    y = x+2
                    self.step.genInfo(" Y  value: %s" % y)
                    for y in range(total):
                        m1 = re.search(r'\d+\.\d+\.\d+\.\d+\/\d+', self.out3[y])
                        if m1 != None:
                            
                            flag=1
                            self.ar1.append(self.out3[y])
                            self.step.genInfo("HERE IS: %s" % self.ar1)
                        else:
                            break
                            
            if len(self.ar1) != 0:
                break                  
        if flag == 0:
            self.step.genInfo(" Can not find Internal IPv4 subnets info. ")
        self.step.genInfo(" ================================= ")    
        self.step.genInfo(self.ar1)  
        self.step.genInfo(" ================================= ")        
        return self.ar1

    def internal_subtable_ipv4_Loop(self):
        loop = 0
        self.ar1 = []
        self.out3 = []
        while loop < 5:
            time.sleep(3)
            self.out1 = self.sphandle.execute('show overlay-common internal-subnets')
            self.out2 = self.out1.split('\n')
            total=len(self.out2)
            for a in range(total):
                b1=self.out2[a].replace('\r','')
                self.out3.append(b1)    
            
            for x in range(total):
                m = re.search(r'Internal IPv4 subnets:', self.out3[x])            
                if m != None:
                    y = x+2
                    for y in range(total):
                        m1 = re.search(r'\d+\.\d+\.\d+\.\d+\/\d+', self.out3[y])
                        if m1 != None:
                            self.step.genInfo("HERE  :   %s" % self.out3[y])
                            self.step.genInfo(" BEFORE THERE  :   %s" % self.ar1)
                            self.ar1.append(self.out3[y])
                            self.step.genInfo(" AFTER THERE  :   %s" % self.ar1)
            loop = loop + 1
            if len(self.ar1) != 0:
                loop = 11
                
        self.step.genInfo(" The ipv4 internal subnet  :   %s" % self.ar1)            
        if len(self.ar1) == 0:
            self.step.genInfo(" Can not find Internal IPv4 subnets info. ")
        return self.ar1

    def internal_subtable_ipv4(self):
        loop = 0
        self.ar1 = []
        self.out3 = []

        time.sleep(3)
        self.out1 = self.sphandle.execute('show overlay-common internal-subnets')
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        for a in range(total):
            b1=self.out2[a].replace('\r','')
            self.out3.append(b1)    
            
        for x in range(total):
            m = re.search(r'Internal IPv4 subnets:', self.out3[x])            
            if m != None:
                y = x+2
                for y in range(total):
                    m1 = re.search(r'\d+\.\d+\.\d+\.\d+\/\d+', self.out3[y])
                    if m1 != None:
                        self.step.genInfo("HERE  :   %s" % self.out3[y])
                        self.step.genInfo(" BEFORE THERE  :   %s" % self.ar1)
                        self.ar1.append(self.out3[y])
                        self.step.genInfo(" AFTER THERE  :   %s" % self.ar1)
        loop = loop + 1
        if len(self.ar1) != 0:
            loop = 11
                
        self.step.genInfo(" The ipv4 internal subnet  :   %s" % self.ar1)            
        if len(self.ar1) == 0:
            self.step.genInfo(" Can not find Internal IPv4 subnets info. ")
        return self.ar1

    def internal_subtable_ipv6(self):
        flag = 0
        self.ar1 = []
        self.out3 = []
        self.out1 = self.sphandle.execute('show overlay-common internal-subnets')
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        for a in range(total):
                b1=self.out2[a].replace('\r','')
                self.out3.append(b1)    

        for x in range(total):
            m = re.search(r'Internal IPv6 subnets:', self.out3[x])  
            self.step.genInfo(self.out3[x])             
            if m != None:
                self.step.genInfo(" Inside IPv6 ")
                y = x+2
                for y in range(total):                      
                    m1 = re.search((r'[a-z|0-9]+::\/\d+'), self.out3[y])
                    m2 = re.search((r'[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y])
                    m3 = re.search((r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y]) 
                    m4 = re.search((r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y])
                    m5 = re.search((r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y])
                    m6 = re.search((r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y])
                    m7 = re.search((r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+::\/\d+'), self.out3[y])
                    m8 = re.search(r'[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+:[a-z|0-9]+\/\d+', self.out3[y])                    
                                      
                    if m1 != None or m2 != None or m3 != None or m4 != None or m5 != None or m6 != None or m7 != None or m8 != None:
                        
                        self.ar1.append(self.out3[y])  
            
            if len(self.ar1) != 0:
                loop = 11                        
                                            
        self.step.genInfo(" The ipv6 internal subnet   :   %s" % self.ar1)            
        if len(self.ar1) == 0:
            self.step.genInfo(" Can not find Internal IPv6 subnets info. ")
        return self.ar1

    def getFlowID(self, ipadd):        
        self.out1 = self.sphandle.execute('_spsshell') 
        self.sphandle.execute('tunbug 722')
        self.out1 = self.sphandle.execute('tunbug 723 | grep %s -B 27' % ipadd)
        #self.out1 = self.sphandle.execute('sc sh active-flows | grep %s' % ipadd)  
        self.step.genInfo(self.out1)
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        self.step.genInfo('Total number: %s ' % total) 
        for x in self.out2:
            self.step.genInfo(x) 
            self.step.genInfo(" ================================================ ") 
            m1 = re.search(r'DAT', x)
            if m1 != None:
                m2 = re.search(r'\d+\s', x)
                if m2 != None:
                    flowid = m2.group()
                    self.step.genInfo('The flowid : %s' % flowid)
                    return  flowid
 
    def find_ipv4_local_default_route(self):
        flag = 'yes'
        str1 = ''
        self.out1 = self.sphandle.execute('show subnet dump')
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        self.out3 = []
        for a in range(total):
            b1=self.out2[a].replace('\r','')
            self.out3.append(b1)  
        self.step.genInfo(self.out3)  
        self.step.genInfo(" ====================================================== ")        
        for x in self.out3:
            s1 = x.split()
            if s1[0] == 'default':
                self.step.genInfo(s1)  
                self.step.genInfo(" ****************************************************** ")   
                m1 = re.search(r'\d+\.\d+\.\d+\.\d+', s1[2])
                if len(s1) >= 10:
                    m2 = re.search(r'LOCAL', s1[-1])
                    if m1 != None and m2 != None:
                        self.step.genInfo('Found ipv4 local default route')
                        str1 = (('subnet 0.0.0.0/0 nexthop ')) + '%s' % m1.group()
                        return flag, str1
                    else:
                        flag = 'no'
        self.step.genInfo(' Not find ipv4 local default route')        
        return flag, str1

    def find_ipv4_remote_default_route(self):
        flag = 'yes'
        self.out1 = self.sphandle.execute('show subnet dump')
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        self.out3 = []
        for a in range(total):
            b1=self.out2[a].replace('\r','')
            self.out3.append(b1)    
        self.step.genInfo(self.out3)  
        self.step.genInfo(" ====================================================== ")        
        for x in self.out3:
            s1 = x.split()
            if s1[0] == 'default':
                self.step.genInfo(s1)  
                self.step.genInfo(" ****************************************************** ")   
                m2 = re.search(r'LRN_SPS', s1[7])                
                if m2 != None:
                    self.step.genInfo('Found ipv4 remote learn default route')
                    return flag
                else:
                    flag = 'no'
        self.step.genInfo(' Not find ipv4 remote learn default route')
        return flag

    def countTunnels(self):
        count = 0
        self.out1 = self.sphandle.execute('show tunnel summary')    
        self.out2 = self.out1.split('\n')
        total=len(self.out2)
        for x in self.out2:
            self.step.genInfo(x)
        self.step.genInfo( " &&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&& ")
        self.out3 = self.out2[3::]
        for x in self.out3:
            self.step.genInfo('   ===========================   ')
            self.step.genInfo(x)
            m1 = re.search(r'[Tunnel|tunnel|pass]', x)
            if m1 != None:
                count = count + 1
        self.step.genInfo("Count : %s" % count)

    def check_interface(self, interf):
        self.out1 = self.sphandle.execute('show interface %s ' % interf)
        self.out2 = self.out1.split('\n')
        total=len(self.out2) 
        for x in self.out2:           
            m1 = re.search(r'Admin up:\s+(\w+)', x)
            if m1 != None:
                self.step.genInfo(m1.group(1)) 
                status = m1.group(1)
                return status

    def remove_label(self):
        self.out1 = self.sphandle.execute('show run ')
        self.out2 = self.out1.split('\n')
        total=len(self.out2) 
        for x in self.out2:           
            m1 = re.search(r'rtr\d.*label', x)    
            if m1 != None:
                s1 = m1.group()
                self.step.genInfo(" Has an interface/ip with label, found it, remove it.")
                self.sphandle.execute('no system router %s' % s1)

    def AdminUpWan(self, wanInterf):
        y = 0
        for x in wanInterf:
            while y < 3:
                #self.step.genInfo('value of y: %s' % y)
                self.sphandle.execute('no interface %s shut' % x)
                time.sleep(3)
                status = self.check_interface(x)
                if status == 'yes':
                    break
                y = y + 1

    def Show_Subnet_Dump_list(self, ipadd):
        self.a = self.sphandle.execute('show subnet dump')
        subnetDict=[]
        self.a1=self.a.split('\n')
        if len(self.a1) < 5:
            self.step.genInfo(" NO route ")
            return subnetDict
        else:
            subnetDict=[]
            for x in self.a1:
                #self.step.genInfo(x)
                self.b1 = x.split()
                #self.step.genInfo(self.b1)
                if self.b1[0] == ipadd:
                    self.step.genInfo('match: %s' % self.b1)
                    subnetDict.append(x)
            if len(subnetDict) == 0:
                self.step.genInfo(' not match')
                      
        return subnetDict

    def Admin_Distance_Info(self):
        self.a = self.sphandle.execute("show subnet")
        adinfo = {}
        self.a1 = self.a.split('\n')
        for x in self.a1:
            self.step.genInfo(x)
            m1 = re.search(r'Admin Distance', x)
            if m1 != None:
                idx = self.a1.index(x)
                self.step.genInfo("index : %s" % idx)
                x1 = x.split(',')
                for y in x1:
                    m2 = re.search(r'(Local)\s=\s(\d+)', y)
                    m3 = re.search(r'(BGP-BR)\s=\s(\d+)', y)
                    m4 = re.search(r'(BGP-TR)\s=\s(\d+)', y)
                    m5 = re.search(r'(BGP-PE)\s=\s(\d+)', y)
                    m6 = re.search(r'(Sub-Shared)\s=\s(\d+)', y)
                    m7 = re.search(r'(BGP-Rem)\s=\s(\d+)', y)
                    m8 = re.search(r'(OSPF)\s=\s(\d+)', y)
                    m9 = re.search(r'(OSPF-REM)\s=\s(\d+)', y)
                    m10 = re.search(r'(System Default)\s=\s(\d+)', y)
                    if m2 != None:
                        kname = m2.group(1)
                        value1 = m2.group(2)
                        adinfo.update({kname:value1})
                    if m3 != None:
                        kname = m3.group(1)
                        value1 = m3.group(2)
                        adinfo.update({kname:value1})   
                    if m4 != None:
                        kname = m4.group(1)
                        value1 = m4.group(2)
                        adinfo.update({kname:value1})   
                    if m5 != None:
                        kname = m5.group(1)
                        value1 = m5.group(2)
                        adinfo.update({kname:value1})                      
                    if m6 != None:
                        kname = m6.group(1)
                        value1 = m6.group(2)
                        adinfo.update({kname:value1}) 
                    if m7 != None:
                        kname = m7.group(1)
                        value1 = m7.group(2)
                        adinfo.update({kname:value1})                         
                    if m8 != None:
                        kname = m8.group(1)
                        value1 = m8.group(2)
                        adinfo.update({kname:value1}) 
                    if m9 != None:
                        kname = m9.group(1)
                        value1 = m9.group(2)
                        adinfo.update({kname:value1}) 
        return adinfo

    def TotalRoutesNum_InSubnet(self):
        self.a = self.sphandle.execute("show subnet")
        adinfo = {}
        self.a1 = self.a.split('\n')
        for x in self.a1:
            self.step.genInfo(x)
            m1 = re.search(r'Route Table:\s+(\d+)\/(\d+)', x)
            if m1 != None:
                adinfo.update({'currentNumberRoute':m1.group(1)})

    def new_Admin_Distance_Info(self):
        self.a = self.sphandle.execute("show subnet")
        adinfo = {}
        self.a1 = self.a.split('\n')
        for x in self.a1:
            self.step.genInfo(x)
            m1 = re.search(r'Admin Distance', x)
            if m1 != None:
                idx = self.a1.index(x)
                self.step.genInfo("index : %s" % idx)
                x1 = x.split(',')
                # Match all fields
                matches = re.findall(r'([\w\-\s]+)\s*=\s*(\d+)', str(x))

                # Convert to dict
                admin_distance = {key.strip(): value for key, value in matches}

                """for y in x1:
                    m2 = re.search(r'(Local)\s=\s(\d+)', y)
                    m3 = re.search(r'(IBGP)\s=\s(\d+)', y)
                    m4 = re.search(r'(EBGP)\s=\s(\d+)', y)
                    #m5 = re.search(r'(BGP-PE)\s=\s(\d+)', y)
                    m6 = re.search(r'(Sub-Shared)\s=\s(\d+)', y)
                    m7 = re.search(r'(BGP-Rem)\s=\s(\d+)', y)
                    m8 = re.search(r'(OSPF)\s=\s(\d+)', y)
                    m9 = re.search(r'(OSPF-REM)\s=\s(\d+)', y)
                    m10 = re.search(r'(System Default)\s=\s(\d+)', y)
                    if m2 != None:
                        kname = m2.group(1)
                        value2 = m2.group(2)
                        adinfo.update({kname:value2})
                    if m3 != None:
                        kname = m3.group(1)
                        value3 = m3.group(2)
                        adinfo.update({kname:value3})  
                                            
                    if m4 != None:
                        kname = m4.group(1)
                        value4 = m4.group(2)
                        adinfo.update({kname:value4})   
                    #if m5 != None:
                    #    kname = m5.group(1)
                    #    value1 = m5.group(2)
                    #    adinfo.update({kname:value1})                      
                    if m6 != None:
                        kname = m6.group(1)
                        value6 = m6.group(2)
                        adinfo.update({kname:value6}) 
                        
                    if m7 != None:
                        kname = m7.group(1)
                        value7 = m7.group(2)
                        adinfo.update({kname:value7})                         
                    if m8 != None:
                        kname = m8.group(1)
                        value8 = m8.group(2)
                        adinfo.update({kname:value8}) 
                    if m9 != None:
                        kname = m9.group(1)
                        value9 = m9.group(2)
                        adinfo.update({kname:value9}) 
                    """
        return admin_distance

    def show_vrrp(self):
        y = 0
        self.a = self.sphandle.execute("show vrrp")
        adinfo = {}
        self.a1 = self.a.split('\n')
        #self.step.genInfo("how many: %s" % len(self.a1))
        while y < 10:           
            if len(self.a1) == 2 or len(self.a1) < 3:
                self.step.genInfo("VRRP is not configed, can not get show vrrp output.")
                self.a = self.sphandle.execute("show vrrp")
                self.a1 = self.a.split('\n')
                y = y +1
                time.sleep(5)
            else:
                y = 100
        if y != 100:
            raise AssertionError("VRRP is not configed, can not get show vrrp output.")
        for x in self.a1:  
            #self.step.genInfo("value of x: %s" % x)        
            m1 = re.search(r'(Virtual IP address)\s+:\s+(\d+\.\d+\.\d+\.\d+)', x)
            if m1 != None:
                value1 = m1.group(2)
                adinfo.update({'Virtual_ip':value1}) 
                #self.step.genInfo(json.dumps(adinfo, indent=4))
                continue                     
            m2 = re.search(r'(Admin)\s+:\s+(\w+)', x)
            if m2 != None:
                value2 = m2.group(2)
                adinfo.update({'Admin':value2})
                #self.step.genInfo(json.dumps(adinfo, indent=4))
                continue    
            m3 = re.search(r'(Preemption Enabled)\s+:\s+(\w+)', x)
            if m3 != None:
                value3 = m3.group(2)
                adinfo.update({'Preemption_Enabled':value3})
                #self.step.genInfo(json.dumps(adinfo, indent=4))
                continue
            m4 = re.search(r'(Current Priority)\s+:\s+(\d+)', x)
            if m4 != None:
                value4 = m4.group(2)
                adinfo.update({'Current_Priority':value4})
                #self.step.genInfo(json.dumps(adinfo, indent=4))
                continue
            m5 = re.search(r'(Current State)\s+:\s+(\w+)', x)
            if m5 != None:
                value5 = m5.group(2)
                adinfo.update({'Current_State':value5})
                #self.step.genInfo(json.dumps(adinfo, indent=4))
                continue
            m6 = re.search(r'(Master IP address)\s+:\s+(\d+\.\d+\.\d+\.\d+)', x)
            if m6 != None:
                value6 = m6.group(2)
                adinfo.update({'Master_IP_address':value6})
                    
        self.step.genInfo(" ==================================================== ")
        self.step.genInfo(json.dumps(adinfo, indent=4))
        return adinfo

    def Check_BGP_GracefulRestart_status(self, status='Yes'):   
        self.step.genInfo("The input value of status : %s" % status)    
        y = 0
        while y < 20:
            time.sleep(5)
            #self.ospfc=['show bgp summary']
            #out1 = self.sp2.config_SP_OSPF(self.ospfc)  
            out1 = self.sphandle.execute("show bgp summary")
            self.step.genInfo(" ==================================================== ")
            self.step.genInfo(out1)
            m = re.search(r'Graceful restart enabled: (%s)' % status, out1)
            if m != None:
                if m.group(1) == '%s' % status:
                    self.step.genInfo(" BGP Graceful Restart status: %s" % m.group(1))
                    y = 100
                    break
                else:
                    y = y+1
        if y != 100:
            raise AssertionError(" Can't enable  or disable bgp graceful restart in SP2. ")   
        else: 
            if status == "Yes":
                self.step.genInfo(" SP2 BGP Graceful Restart is Enabled. ")
            else:
                self.step.genInfo(" SP2 BGP Graceful Restart is Disabled. ")

    def Show_BGP_Summary(self):
            out1 = self.sphandle.execute("show bgp summary")
            self.step.genInfo(" ==================================================== ")
            out2 = out1.split("\n")
            self.step.genInfo(out2)
            bgpsDt = {}
            for x in out2:
                self.step.genInfo(x)
                m1 = re.search(r'Local BGP Router ID:\s+(\d+\.\d+\.\d+\.\d+)\; ASN:\s+(\d+)', x)
                if m1 != None:
                    #self.step.genInfo(" HOW ABOUT HERE ")
                    bgpsDt.update({'Local_BGP_router_id':m1.group(1)})
                    bgpsDt.update({'ASN':m1.group(2)}) 
                    self.step.genInfo(" ***  **** ")
                    self.step.genInfo(bgpsDt)
                    continue
                m2 = re.search(r'Graceful restart enabled: (\w+)', x) 
                if m2 != None:
                    bgpsDt.update({'Graceful_restart_enabled':m2.group(1)})
                    continue
                m3 = re.search(r'Max restart time: (\d+) secs, Stale Path Time (\d+) secs', x)
                if m3 != None:
                    bgpsDt.update({'Max_restart_time':m3.group(1)})
                    bgpsDt.update({'Stale_path_time':m3.group(2)})
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo(bgpsDt)
            return bgpsDt

    def NextHop_Self_status(self, ipa):
        #bgpD = self.getBGPInfo()  
        #self.step.genInfo(json.dumps(bgpD, indent = 4))  
        self.flag1 = "no"
        self.step.genInfo(ipa)
        out1 = self.sphandle.execute("show bgp neighbor")
        self.step.genInfo(" ==================================================== ")
        out2 = out1.split("\n")
        self.step.genInfo(json.dumps(out2, indent = 4))
        #self.step.genInfo(" ====================2================================ ")
        #out2 = out2[<redacted-ip>]
        #self.step.genInfo(json.dumps(out2, indent = 4))
        for x in out2:
            m1 = re.search(r'%s' % ipa, x)
            if m1 != None:
                x1 = out2.index(x)
                for y in range(1,9):
                    z = x1+y
                    m2 = re.search(r'Next Hop Self: (\w+)', out2[z])
                    #self.step.genInfo(" = = = = = = = = = = = = = ")
                    #self.step.genInfo(out2[z])
                    #self.step.genInfo(" = = = = = = = = = = = = = ")
                    if m2 != None:                        
                        self.step.genInfo("NextHop Self status : %s " % m2.group(1))   
                        self.flag1 = "yes"
                        return m2.group(1)
                                         
                    #else:
                    #    self.step.genInfo(" Not match ")                    
        if self.flag1 == "no":
            self.step.genInfo(" Can not find Next hop self status . ")
            raise AssertionError(" Can not find Next hop self status . ")

    def Show_SubnetDebug_LookupRoute(self, ipa):
        self.o1 = {}
        self.bba = self.sphandle.execute("show subnet debug lookup route %s" % ipa) 
        #self.bba = self.sphandle.execute("sh subnet debug lookup route <redacted-ip>")
        self.step.genInfo(" &&&&&&&&&&&&&&&&&&&&&&&&& ")
        self.step.genInfo(self.bba)
        self.step.genInfo(" &&&&&&&&&&&&&&&&&&&&&&&&& ")
        self.bba1 = self.bba.split('\n')  
        
        self.step.genInfo(" ** self.bba1 ** ")
        self.step.genInfo(json.dumps(self.bba1, indent=4))
        self.step.genInfo(" ** self.bba1 ** ") 
        
        for x in self.bba1:
            x = x.replace('\r','')
            self.step.genInfo(x)
            self.step.genInfo(" ======================= ")
            m1 = re.search(r'ipaddr:\s+(.*)', x)
            if m1 != None:
                self.step.genInfo(" IS HERE ")
                self.step.genInfo(m1.group(1))
                self.o1.update({'ipaddr':m1.group(1)})
                
            m2 = re.search(r'decision:\s(.*)', x)
            if m2 != None:
                self.o1.update({'decision':m2.group(1)})            
            m3 = re.search(r'eth:\s(.*)', x)
            if m3 != None:
                self.o1.update({'eth':m3.group(1)})
            m4 = re.search(r'tunnel:\s(.*)', x)
            if m4 != None:
                self.o1.update({'tunnel':m4.group(1)})
            m5 = re.search(r'intf:\s(.*)', x)
            if m5 != None:
                self.o1.update({'intf':m5.group(1)})
            m6 = re.search(r'mtu:\s(.*)', x)
            if m6 != None:
                self.o1.update({'mtu':m6.group(1)})
            
        self.step.genInfo(" +++++++++++++++++++++++++++++ ")
        self.step.genInfo(json.dumps(self.o1, indent=4))
        return self.o1

    def get_route_metric_subnetTable(self, ipa_32):
        self.out1 = self.sphandle.execute('show subnet dump')             
        self.out1 = self.out1.split('\n')
        self.step.genInfo(json.dumps(self.out1, indent=4))
        for x in self.out1:
            m1 = re.search(r"%s" % ipa_32, x)
            if m1 != None:
                m2 = re.search(r"metric (\d+)", x)
                if m2 != None:
                    self.step.genInfo(m2.group(1))
                    return m2.group(1)

    def get_route_source_subnetTable(self, ipa_32):
        self.out1 = self.sphandle.execute('show subnet dump')             
        self.out1 = self.out1.split('\n')
        self.step.genInfo(json.dumps(self.out1, indent=4))
        for x in self.out1:
            m1 = re.search(r"%s" % ipa_32, x)
            if m1 != None:
                m2 = re.search(r"via (\d+\.\d+\.\d+\.\d+)", x)
                if m2 != None:
                    self.step.genInfo(m2.group(1))
                    return m2.group(1)

    def get_route_local_EBGP_IBGP_source_subnetDump(self, ipa_32):
        self.out1 = self.sphandle.execute('show subnet dump')             
        self.out1 = self.out1.split('\n')
        self.step.genInfo(json.dumps(self.out1, indent=4))
        for x in self.out1:
            m1 = re.search(r"%s" % ipa_32, x)
            if m1 != None:
                m2 = re.search(r"LRN_BGP/IBGP,(\d+\.\d+\.\d+\.\d+)", x)
                m3 = re.search(r"LRN_BGP/EBGP,(\d+\.\d+\.\d+\.\d+)", x)
                if m2 != None:
                    self.step.genInfo(m2.group(1))
                    return m2.group(1)                   
                elif m3 != None:
                    self.step.genInfo(m3.group(1))
                    return m3.group(1)

    def get_flags_subnetDump(self, ipa_32):
        self.out1 = self.sphandle.execute('show subnet dump')             
        self.out1 = self.out1.split('\n')
        self.step.genInfo(json.dumps(self.out1, indent=4))
        for x in self.out1:
            m1 = re.search(r"%s" % ipa_32, x)
            if m1 != None:
                m2 = re.search(r"flags:(.*)", x)
                if m2 != None:
                    return m2.group(1)

    def get_originalNH_subnetDump(self, ipa_32):
        """
        [admin@bgpreg-ecva root]# sc show subnet dump | grep <redacted-ip>/32
        <redacted-ip>/32 via <redacted-ip> dev None metric 70 proto dynamic flags:UP,LRN_BGP/IBGP,<redacted-ip>,ADV,ADV_OSPF,ADV_BGP

        we can get the third column to check if it is the same as expected original next-hop
        """
        self.step.genInfo('Check and get expected route [%s] original next-hop' % ipa_32)
        applianceCliToShell(self.sphandle)
        for num in range(1, 21):
            ret_cnt = self.sphandle.execute("sc show subnet dump | grep '%s ' | wc -l" % ipa_32)
            act_cnt = int(ret_cnt)
            self.step.genInfo('Loop: %s, act_cnt: %s' % (num, act_cnt))
            if act_cnt >= 1:
                ret_output = self.sphandle.execute("sc show subnet dump | grep '%s '" % ipa_32)
                o = re.search('original nexthop[ ]+([^,]+)', ret_output)
                assert_true(o, "Failed to find 'original nexthop'")
                orig_nh = o.group(1)
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.sphandle)
        self.step.genInfo('route: %s, original next-hop: %s' % (ipa_32, orig_nh))
        return orig_nh

    def chk_interface_ip(self, interf, ipa=''):
        ret_2 = self.sphandle.execute('show interface %s' % interf, timeout=60)
        if_ip_addr = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret_2, re.M)
        self.step.genInfo("if_ip_addr: %s" % if_ip_addr)
        self.step.genInfo("interface %s ip address: %s, expected: %s" % (interf, if_ip_addr[0], ipa))
        return if_ip_addr[0]

    def createRoutemapSub(self, app, map_name, map_type="subshare-out", action="permit"):
        """
        :param app: self.sps[0],self.sps[1]...
        :param map_type: subshare-out
        :param action:
        :return:
        """
        json_data = applianceGetBySp("redistributionMaps?mapType=%s" % map_type, app)
        rtmap_data = {
            map_name: {
                "map_type": map_type,
                "prio": {
                    19: {
                        "match": {
                            "src_proto": "local"
                        },
                        "self": 19,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    },
                    20: {
                        "match": {
                            "src_proto": "ospf"
                        },
                        "self": 20,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    },
                    21: {
                        "match": {
                            "src_proto": "bgp"
                        },
                        "self": 21,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    }
                }
            }
        }
        json_data.update(rtmap_data)
        self.step.genInfo(json_data)
        out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, json_data, app)

    def createRoutemapOSPF(self, app, map_name, map_type="ospf-out", src_proto="subshare", ospf_tag="", metric="", ospf_rtype="1", action="permit"):
        rule_data = {"enabled": True, "gms_marked": False, "match": {}, "set": {}}
        rule_data["match"]["src_proto"] = src_proto
        rule_data["set"]["ospf_rtype"] = ospf_rtype
        rule_data["set"]["action"] = action
        if ospf_tag != "":
            rule_data["set"]["ospf_tag"] = ospf_tag
        if metric != "":
            rule_data["set"]["metric"] = metric
        rtmap_data = {}
        rtmap_data[map_name] = {}
        rtmap_data[map_name]["self"] = map_name
        rtmap_data[map_name]["map_type"] = map_type
        rtmap_data[map_name]["prio"] = {}
        rtmap_data[map_name]['prio']['19'] = rule_data

        self.step.genInfo(rtmap_data)
        out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, rtmap_data, app)

    def addRoutemap(self, app, map_name, map_type="subshare-out", prio="10", src_proto="bgp", ospf_tag=None, metric=None, ospf_rtype=None, action="permit", bgp_lcl_pref=None, bgp_med=None, bgp_community=None, nhop_addr=None, bgp_asn_prepend_cnt=None,match_ospf_tag=None,match_prefix=None,match_comm_flt=None,match_ospf_rtype=None):
        """
        :param app: self.sps[0],self.sps[1]...
        :param map_name:
        :param map_type: subshare-out, ospf-out
        :param prio:
        :param src_proto: local, bgp
        :param ospf_tag:
        :param metric:
        :param ospf_rtype:
        :param action:
        :return:
        """
        if map_type == "subshare-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, app)
        elif map_type == "ospf-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, app)
        elif map_type == "bgp-out":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, app)
        elif map_type == "bgp-in":
            cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, app)
        else:
            self.step.genInfo(" Please check map type!!!")
            assert_true(map_type, "subshare-out")

        self.step.genInfo("Route map before:%s" % cur_data)
        tmp = {map_name: ""}
        rule_data = {"enabled": True, "gms_marked": False, "match": {}, "set": {}}
        rule_data["match"]["src_proto"] = src_proto
        if match_ospf_tag is not None:
            rule_data["match"]["ospf_tag"] = match_ospf_tag
        if match_prefix is not None:
            rule_data["match"]["prefix"] = match_prefix
        if match_comm_flt is not None:
            rule_data["match"]["comm_flt"] = match_comm_flt
        if match_ospf_rtype is not None:
            rule_data["match"]["ospf_rtype"] = match_ospf_rtype
        if ospf_tag is not None:
            rule_data["set"]["ospf_tag"] = ospf_tag
        if metric is not None:
            rule_data["set"]["metric"] = metric
        if ospf_rtype is not None:
            rule_data["set"]["ospf_rtype"] = ospf_rtype
        if action is not None:
            rule_data["set"]["action"] = action
        if bgp_lcl_pref is not None:
            rule_data["set"]["bgp_cl_pref"] = bgp_lcl_pref
        if bgp_med is not None:
            rule_data["set"]["bgp_med"] = bgp_med
        if bgp_community is not None:
            rule_data["set"]["bgp_community"] = bgp_community
        if nhop_addr is not None:
            rule_data["set"]["nhop_addr"] = nhop_addr
        if bgp_asn_prepend_cnt is not None:
            rule_data["set"]["bgp_asn_prepend_cnt"] = bgp_asn_prepend_cnt

        if map_name not in cur_data:
            cur_data[map_name] = {}
            cur_data[map_name]["self"] = map_name
            cur_data[map_name]["map_type"] = map_type
            cur_data[map_name]["prio"] = {}
        cur_data[map_name]['prio'][prio] = rule_data
        self.step.genInfo("Route map after:%s" % cur_data)

        if map_type == "subshare-out":
            out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, cur_data, app)
        elif map_type == "ospf-out":
            out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, cur_data, app)
        elif map_type == "bgp-out":
            self.configBGPrm = True
            out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, cur_data, app)
        elif map_type == "bgp-in":
            self.configBGPrm = True
            out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, cur_data, app)
        else:
            self.step.genInfo(" Please check map type!!!")

    def delRoutemap(self, sp, map_name=[]):
        if map_name:
            list(map(lambda x: sp.execute('no rtmap %s' % x), map_name))
        else:
            cmds = ['system auto-subnet route-map default_rtmap_to_subsh outbound',
                    'ospf redistribute route-map default_rtmap_to_ospf outbound',
                    'no rtmap rtmapSub',
                    'no rtmap rtmapOSPF']
            list(map(lambda x: sp.execute(x), cmds))
            if self.configBGPrm:
                for sps in self.sps:
                    bgpOutOri = {
                        'default_rtmap_bgp_outbound_pe': {'map_type': 'bgp-outbound', 'self': 'default_rtmap_bgp_outbound_pe',
                                                          'prio': {
                                                              '65495': {'comment': '', 'set': {'action': 'deny'}, 'self': 65495,
                                                                        'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'ss-bgp'}},
                                                              '65505': {'comment': '', 'set': {'action': 'permit'},
                                                                        'self': 65505, 'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'local'}},
                                                              '65485': {'comment': '', 'set': {'action': 'deny'}, 'self': 65485,
                                                                        'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'ss-ospf'}},
                                                              '65515': {'comment': '', 'set': {'action': 'deny'}, 'self': 65515,
                                                                        'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'subshare'}},
                                                              '65525': {'comment': '', 'set': {'action': 'permit'},
                                                                        'self': 65525, 'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'ospf'}},
                                                              '65535': {'comment': '', 'set': {'action': 'permit'},
                                                                        'self': 65535, 'enabled': True, 'gms_marked': False,
                                                                        'match': {'src_proto': 'bgp'}}}},
                        'default_rtmap_bgp_outbound_br': {'map_type': 'bgp-outbound', 'self': 'default_rtmap_bgp_outbound_br',
                                                          'prio': {'65495': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65495, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'ss-bgp'}},
                                                                   '65505': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65505, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'local'}},
                                                                   '65485': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65485, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'ss-ospf'}},
                                                                   '65515': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65515, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'subshare'}},
                                                                   '65525': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65525, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'ospf'}},
                                                                   '65535': {'comment': '', 'set': {'action': 'permit'},
                                                                             'self': 65535, 'enabled': True,
                                                                             'gms_marked': False,
                                                                             'match': {'src_proto': 'bgp'}}}}}
                    appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, bgpOutOri, sps)

                    bgpinOri = {
                        'default_rtmap_bgp_inbound_br': {'map_type': 'bgp-inbound', 'self': 'default_rtmap_bgp_inbound_br',
                                                         'prio': {'65535': {'comment': '',
                                                                            'set': {'action': 'permit', 'bgp_lcl_pref': '100'},
                                                                            'self': 65535, 'enabled': True, 'gms_marked': False,
                                                                            'match': {'src_proto': 'bgp'}}}},
                        'default_rtmap_bgp_inbound_pe': {'map_type': 'bgp-inbound', 'self': 'default_rtmap_bgp_inbound_pe',
                                                         'prio': {'65535': {'comment': '',
                                                                            'set': {'action': 'permit', 'bgp_lcl_pref': '100'},
                                                                            'self': 65535, 'enabled': True, 'gms_marked': False,
                                                                            'match': {'src_proto': 'bgp'}}}}}
                    appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, bgpinOri, sps)
