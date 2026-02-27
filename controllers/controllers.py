import json
import requests
from odoo.tests import Form
import werkzeug.wrappers
from werkzeug import Response


from odoo import api, models, fields, _
from odoo import http, _, exceptions
from odoo.http import content_disposition, request, route
import io
import xlsxwriter


class AddBundlingRestApi(http.Controller):
    @http.route(['/api/header/'], type='http', auth='public', methods=['GET'], csrf=False)
    def add_bundling_get(self, **params):
        bundling_header = request.env['tagihan.bulanan'].sudo().search([])
        
        dict_bundling = {}
        header_bundling = []
        for b in bundling_header:
            dict_tagihan_line = {}
            header_tagihan_line = []
            for t in b.tagihan_line:
                dict_tagihan_line = {'id': t.id, 'emplo_ids': t.emplo_ids.name, 'total': t.total}
                header_tagihan_line.append(dict_tagihan_line)
            dict_bundling = {'id': b.id, 'ref': b.ref, 'mastertagihan_id': b.mastertagihan_id.name, 'tagihan_line': header_tagihan_line, 'price': b.price}
            header_bundling.append(dict_bundling)

            print('===============', header_bundling)
        
        data = {
            'status': 200,
            'message': 'success',
            'response': header_bundling
            
        }
        try:
            return werkzeug.wrappers.Response(
                status=200,
                content_type='application/json; charset=utf-8',
                response=json.dumps(data)
            )
        except:
            return werkzeug.wrappers.Response(
                status=400,
                content_type='application/json; charset=utf-8',
                headers=[('Access-Control-Allow-Origin', '*')],
                response=json.dumps({
                    'error': 'Error',
                    'error_descrip': 'Error Description',
                })
            )

    # @http.route(['/api/detail/'], type='json', auth='public', methods=['POST'], csrf=False)
    # def add_bundling_post(self, **params):
    #     bundling_detail = request.env['bundling.detail'].sudo().search([])
    #     dict_bundling = {}
    #     detail_bundling = []
    #     for b in bundling_detail:
    #         dict_bundling = {'comp': b.comp, 'style': b.style, 'orc': b.orc, 
    #                          'comm': b.comm, 'color': b.color, 'sizecup': b.sizecup,
    #                          'qtysize': b.qtysize}
    #         detail_bundling.append(dict_bundling)
        
    #     data = {
    #         'status': 200,
    #         'message': 'Success',
    #         'response': detail_bundling
            
    #     }
    #     return data
        