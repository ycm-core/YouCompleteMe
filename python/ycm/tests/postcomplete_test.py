# encoding: utf-8
#
# Copyright (C) 2015-2016 YouCompleteMe contributors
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

from ycm.tests.test_utils import MockVimModule
MockVimModule()

import contextlib
import json
from hamcrest import assert_that, equal_to, none
from unittest import TestCase
from unittest.mock import MagicMock, DEFAULT, call, patch

from ycmd.utils import ToBytes
from ycm.client.completion_request import ( CompletionRequest,
                                            _GetRequiredNamespaceImport )
from ycm.client.omni_completion_request import OmniCompletionRequest


def CompleteItemIs( word, abbr = None, menu = None,
                    info = None, kind = None, **kwargs ):
  item = {
    'word': ToBytes( word ),
    'abbr': ToBytes( abbr ),
    'menu': ToBytes( menu ),
    'info': ToBytes( info ),
    'kind': ToBytes( kind ),
  }
  item.update( **kwargs )
  return item


def GetVariableValue_CompleteItemIs( word, abbr = None, menu = None,
                                     info = None, kind = None, **kwargs ):
  def Result( variable ):
    if variable == 'v:completed_item':
      return CompleteItemIs( word, abbr, menu, info, kind, **kwargs )
    return DEFAULT
  return MagicMock( side_effect = Result )


def BuildCompletion( insertion_text = 'Test',
                     menu_text = None,
                     extra_menu_info = None,
                     detailed_info = None,
                     kind = None,
                     extra_data = None ):
  completion = {
    'insertion_text': insertion_text
  }

  if extra_menu_info:
    completion[ 'extra_menu_info' ] = extra_menu_info
  if menu_text:
    completion[ 'menu_text' ] = menu_text
  if detailed_info:
    completion[ 'detailed_info' ] = detailed_info
  if kind:
    completion[ 'kind' ] = kind
  if extra_data:
    completion[ 'extra_data' ] = extra_data
  return completion


def BuildCompletionNamespace( namespace = None,
                              insertion_text = 'Test',
                              menu_text = None,
                              extra_menu_info = None,
                              detailed_info = None,
                              kind = None ):
  return BuildCompletion( insertion_text = insertion_text,
                          menu_text = menu_text,
                          extra_menu_info = extra_menu_info,
                          detailed_info = detailed_info,
                          kind = kind,
                          extra_data = {
                            'required_namespace_import': namespace
                          } )


def BuildCompletionFixIt( fixits,
                          insertion_text = 'Test',
                          menu_text = None,
                          extra_menu_info = None,
                          detailed_info = None,
                          kind = None ):
  return BuildCompletion( insertion_text = insertion_text,
                          menu_text = menu_text,
                          extra_menu_info = extra_menu_info,
                          detailed_info = detailed_info,
                          kind = kind,
                          extra_data = {
                            'fixits': fixits,
                          } )


def CompletedItemWithUserData( user_data ):
  return GetVariableValue_CompleteItemIs( 'Test', user_data = user_data )


def CompletedItemWithExtraData( extra_data ):
  return CompletedItemWithUserData( json.dumps( extra_data ) )


@contextlib.contextmanager
def _SetUpCompleteDone():
  with patch( 'ycm.vimsupport.TextBeforeCursor', return_value = '   Test' ):
    request = CompletionRequest( None )
    request.Done = MagicMock( return_value = True )
    yield request


class PostcompleteTest( TestCase ):
  @patch( 'ycm.vimsupport.CurrentFiletypes', return_value = [ 'ycmtest' ] )
  @patch( 'ycm.vimsupport.GetVariableValue',
          CompletedItemWithExtraData( { 'fixits': [] } ) )
  def test_OnCompleteDone_DefaultFixIt( self, *args ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_Csharp = MagicMock()
      request._OnCompleteDone_FixIt = MagicMock()
      request.OnCompleteDone()
      request._OnCompleteDone_Csharp.assert_not_called()
      request._OnCompleteDone_FixIt.assert_called_once_with( { 'fixits': [] } )


  @patch( 'ycm.vimsupport.CurrentFiletypes', return_value = [ 'cs' ] )
  @patch( 'ycm.vimsupport.GetVariableValue',
          CompletedItemWithExtraData( { 'required_namespace_import': 'NS' } ) )
  def test_OnCompleteDone_CsharpFixIt( self, *args ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_Csharp = MagicMock()
      request._OnCompleteDone_FixIt = MagicMock()
      request.OnCompleteDone()
      request._OnCompleteDone_Csharp.assert_called_once_with(
        { 'required_namespace_import': 'NS' } )
      request._OnCompleteDone_FixIt.assert_not_called()


  @patch( 'ycm.vimsupport.CurrentFiletypes', return_value = [ 'ycmtest' ] )
  @patch( 'ycm.vimsupport.GetVariableValue',
          CompletedItemWithExtraData( { 'fixits': [] } ) )
  def test_OnCompleteDone_NoFixItIfNotDone( self, *args ):
    request = CompletionRequest( None )
    request.Done = MagicMock( return_value = False )
    request._OnCompleteDone_Csharp = MagicMock()
    request._OnCompleteDone_FixIt = MagicMock()
    request.OnCompleteDone()
    request._OnCompleteDone_Csharp.assert_not_called()
    request._OnCompleteDone_FixIt.assert_not_called()


  @patch( 'ycm.vimsupport.CurrentFiletypes', return_value = [ 'ycmtest' ] )
  @patch( 'ycm.vimsupport.GetVariableValue',
          CompletedItemWithExtraData( { 'fixits': [] } ) )
  def test_OnCompleteDone_NoFixItForOmnifunc( self, *args ):
    request = OmniCompletionRequest( 'omnifunc', None )
    request.Done = MagicMock( return_value = True )
    request._OnCompleteDone_Csharp = MagicMock()
    request._OnCompleteDone_FixIt = MagicMock()
    request.OnCompleteDone()
    request._OnCompleteDone_Csharp.assert_not_called()
    request._OnCompleteDone_FixIt.assert_not_called()


  @patch( 'ycm.vimsupport.CurrentFiletypes', return_value = [ 'ycmtest' ] )
  @patch( 'ycm.vimsupport.GetVariableValue',
          GetVariableValue_CompleteItemIs( 'Test' ) )
  def test_OnCompleteDone_NotOurCompletion( self, *args ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_Csharp = MagicMock()
      request._OnCompleteDone_FixIt = MagicMock()
      request.OnCompleteDone()
      request._OnCompleteDone_Csharp.assert_not_called()
      request._OnCompleteDone_FixIt.assert_not_called()


  def test_GetRequiredNamespaceImport_ReturnNoneForNoExtraData( self ):
    assert_that( _GetRequiredNamespaceImport( {} ), none() )


  def test_GetRequiredNamespaceImport_ReturnNamespaceFromExtraData( self ):
    namespace = 'A_NAMESPACE'
    assert_that( _GetRequiredNamespaceImport(
                     BuildCompletionNamespace( namespace )[ 'extra_data' ] ),
                 equal_to( namespace ) )


  def test_GetCompletionExtraData_FromUserData( self ):
    extra_data = { 'required_namespace_import': 'namespace2' }
    with patch( 'ycm.vimsupport.GetVariableValue',
                CompletedItemWithExtraData( extra_data ) ):
      with _SetUpCompleteDone() as request:
        assert_that( request._GetCompletionExtraData(), equal_to( extra_data ) )


  def test_GetCompletionExtraData_NotOurs( self ):
    for completed_item, user_data in [
      # Completion menu closed with no selection
      ( {}, None ),
      # Not one of ours, e.g. Ctrl-X Ctrl-L
      ( None, None ),
      ( None, '' ),
      # Another plugin's user_data
      ( None, 'not json' ),
      ( None, json.dumps( 'a string' ) ),
      ( None, json.dumps( [ 1, 2 ] ) ),
      ( None, { 'a': 'dict' } ),
    ]:
      with self.subTest( completed_item = completed_item,
                         user_data = user_data ):
        if completed_item is None:
          completed_item = CompleteItemIs( 'Test' )
          if user_data is not None:
            completed_item[ 'user_data' ] = user_data
        with patch( 'ycm.vimsupport.GetVariableValue',
                    return_value = completed_item ):
          with _SetUpCompleteDone() as request:
            assert_that( request._GetCompletionExtraData(), none() )


  @patch( 'ycm.vimsupport.InsertNamespace' )
  def test_PostCompleteCsharp_NoNamespaceDoesntInsertNamespace(
      self, insert_namespace ):
    for extra_data in [ {}, BuildCompletionNamespace( None )[ 'extra_data' ] ]:
      with self.subTest( extra_data = extra_data ):
        with _SetUpCompleteDone() as request:
          request._OnCompleteDone_Csharp( extra_data )
          insert_namespace.assert_not_called()


  @patch( 'ycm.vimsupport.InsertNamespace' )
  def test_PostCompleteCsharp_ValueDoesInsertNamespace( self,
                                                        insert_namespace ):
    namespace = 'A_NAMESPACE'
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_Csharp(
        BuildCompletionNamespace( namespace )[ 'extra_data' ] )
      insert_namespace.assert_called_once_with( namespace )


  @patch( 'ycm.vimsupport.ReplaceChunks' )
  def test_PostCompleteFixIt_ApplyFixIt_NoFixIts( self, replace_chunks ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_FixIt(
        BuildCompletionFixIt( [] )[ 'extra_data' ] )
      replace_chunks.assert_not_called()


  @patch( 'ycm.vimsupport.ReplaceChunks' )
  def test_PostCompleteFixIt_ApplyFixIt_EmptyFixIt( self, replace_chunks ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_FixIt(
        BuildCompletionFixIt( [ { 'chunks': [] } ] )[ 'extra_data' ] )
      replace_chunks.assert_called_once_with( [], silent = True )


  @patch( 'ycm.vimsupport.ReplaceChunks' )
  def test_PostCompleteFixIt_ApplyFixIt_NoFixIt( self, replace_chunks ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_FixIt( {} )
      replace_chunks.assert_not_called()


  @patch( 'ycm.vimsupport.ReplaceChunks' )
  def test_PostCompleteFixIt_ApplyFixIt_All( self, replace_chunks ):
    with _SetUpCompleteDone() as request:
      request._OnCompleteDone_FixIt( BuildCompletionFixIt(
        [ { 'chunks': 'one' }, { 'chunks': 'two' } ] )[ 'extra_data' ] )
      replace_chunks.assert_has_calls( [
        call( 'one', silent = True ),
        call( 'two', silent = True ),
      ] )
