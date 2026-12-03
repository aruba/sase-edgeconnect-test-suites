from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import random

class AdminUMAuth(ApplianceMgmt):
    def __init__(self):
        super(AdminUMAuth, self).__init__(["Administration", "Auth/RADIUS/TACACS+"])
        self.ens = self.be.el['vxoa_admin_auth']
        self.tb(index=self.ens['table radius_server_ip'])
        self.ta_tb = self.tb(table=self.ens['text def_tacacs_server_title'], index=self.ens['table tacacs_server_server'])
        
    def getServerCfgListByRest(self, svr_type = 'radius', other_app = 'no'):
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
            svr_cfg = []
            for sub_key in cols_seq:
                svr_cfg.append(cfg_dict[key][sub_key])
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
        
    def setAuthOrderRandomly(self):
        """
        Set authentication order randomly.
        Return: The new configuration of the authentication order, like this: ['RADIUS Server', 'Local', 'TACACS+ Server']
        """
        sec_sel = self.be.icon(attr=self.ens['section auth_content']).loc
        order_sels = [self.be.select(ui_name=self.ens['select def_auth_order_first'], axes='following-sibling', section=sec_sel), \
                        self.be.select(ui_name=self.ens['select def_auth_order_second'], axes='following-sibling', section=sec_sel), \
                        self.be.select(ui_name=self.ens['select def_auth_order_third'], axes='following-sibling', section=sec_sel)]
        order_sels_index = [[0, random.choice(['Local', 'RADIUS Server', 'TACACS+ Server'])], [1,random.choice(['None', 'Local', 'RADIUS Server', 'TACACS+ Server'])], \
                            [2, random.choice(['None', 'Local', 'RADIUS Server', 'TACACS+ Server'])]]
        random.shuffle(order_sels_index)
        order_sels[order_sels_index[0][0]].set('Local')
        order_sels[order_sels_index[1][0]].set(order_sels_index[1][1])
        order_sels[order_sels_index[2][0]].set(order_sels_index[2][1])
        return [order_sels[0].value, order_sels[1].value, order_sels[2].value]

