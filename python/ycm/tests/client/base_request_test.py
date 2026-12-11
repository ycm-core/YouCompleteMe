# Copyright (C) 2017-2018 YouCompleteMe Contributors
#
# This file is part of YouCompleteMe.
#
# YouCompleteMe is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# YouCompleteMe is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with YouCompleteMe.  If not, see <http://www.gnu.org/licenses/>.

from ycm.tests.test_utils import MockVimBuffers, MockVimModule, VimBuffer
MockVimModule()

import json
from concurrent.futures import Future
from hamcrest import ( assert_that,
                       contains_string,
                       equal_to,
                       has_entry,
                       not_ )
from unittest import TestCase
from unittest.mock import MagicMock, patch
from ycm.client.base_request import BaseRequest, BuildRequestData


def _Response( url, body, code = 200 ):
  response = MagicMock()
  response.url = url
  response.code = code
  response.read.return_value = body
  return response


def _Done( value ):
  future = Future()
  future.set_result( value )
  return future


class _SynchronousExecutor:
  def submit( self, func, *args ):
    try:
      return _Done( func( *args ) )
    except Exception as e:
      future = Future()
      future.set_exception( e )
      return future


class BaseRequestTest( TestCase ):
  @patch( 'ycm.client.base_request.GetCurrentDirectory',
          return_value = '/some/dir' )
  def test_BuildRequestData_AddWorkingDir( self, *args ):
    current_buffer = VimBuffer( 'foo' )
    with MockVimBuffers( [ current_buffer ], [ current_buffer ] ):
      assert_that( BuildRequestData(), has_entry( 'working_dir', '/some/dir' ) )


  @patch( 'ycm.client.base_request.GetCurrentDirectory',
          return_value = '/some/dir' )
  def test_BuildRequestData_AddWorkingDirWithFileName( self, *args ):
    current_buffer = VimBuffer( 'foo' )
    with MockVimBuffers( [ current_buffer ], [ current_buffer ] ):
      assert_that( BuildRequestData( current_buffer.number ),
                   has_entry( 'working_dir', '/some/dir' ) )


  @patch( 'ycm.client.base_request._ValidateResponseObject' )
  def test_HandleFuture_LogsResponseWithHandler( self, *args ):
    future = _Done( _Response( 'http://127.0.0.1:1234/completions',
                               b'{"completions": []}' ) )
    with self.assertLogs( 'ycm.client.base_request', 'DEBUG' ) as logs:
      assert_that( BaseRequest().HandleFuture( future ),
                   equal_to( { 'completions': [] } ) )
    assert_that( '\n'.join( logs.output ),
                 contains_string( 'RX /completions: 200\n'
                                  'b\'{"completions": []}\'' ) )


  @patch( 'ycm.client.base_request.urlopen' )
  @patch.object( BaseRequest, 'hmac_secret', b'not very secret' )
  @patch.object( BaseRequest, 'server_location', 'http://127.0.0.1:1234' )
  @patch.object( BaseRequest,
                 'Executor',
                 return_value = _SynchronousExecutor() )
  def test_PostDataToHandlerAsync_DoesNotLogFileContents( self, *args ):
    data = {
      'filepath': '/foo.cc',
      'file_data': { '/foo.cc': { 'contents': 'secret source',
                                  'filetypes': [ 'cpp' ] } },
      'contents': 'more secret source',
    }
    with self.assertLogs( 'ycm.client.base_request', 'DEBUG' ) as logs:
      BaseRequest.PostDataToHandlerAsync( data, 'event_notification' ).result()
    output = '\n'.join( logs.output )
    assert_that( output, contains_string( 'POST ' ) )
    assert_that( output, contains_string( '/foo.cc' ) )
    assert_that( output, not_( contains_string( 'secret source' ) ) )
    # The request itself is unchanged
    sent = args[ 1 ].call_args[ 0 ][ 0 ].data
    assert_that( json.loads( sent ), equal_to( data ) )
