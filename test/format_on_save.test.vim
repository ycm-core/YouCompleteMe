function! SetUp()
  let g:ycm_use_clangd = 1
  let g:ycm_confirm_extra_conf = 0
  let g:ycm_keep_logfiles = 1
  let g:ycm_log_level = 'DEBUG'
  call youcompleteme#test#setup#SetUp()
endfunction

function! TearDown()
  call youcompleteme#test#setup#CleanUp()
endfunction

let s:unformatted = [ 'int main(){', 'return 0;}' ]
let s:formatted = [ 'int main() { return 0; }' ]

" Open a new unformatted C++ file, and return its name
function! s:OpenUnformattedFile()
  let f = tempname() . '.cc'
  call writefile( s:unformatted, f )
  silent execute 'edit' f
  call youcompleteme#test#setup#WaitForInitialParse( {} )
  return f
endfunction

function! s:TearDownFile( f )
  silent %bwipe!
  call delete( a:f )
endfunction

function! SetUp_Test_FormatOnSave_Global()
  call youcompleteme#test#setup#PushGlobal( 'ycm_format_on_save', 1 )
endfunction

function! Test_FormatOnSave_Global()
  let f = s:OpenUnformattedFile()
  silent write
  call assert_equal( s:formatted, getline( 1, '$' ) )
  call assert_equal( s:formatted, readfile( f ) )
  call assert_false( &modified )
  call s:TearDownFile( f )
endfunction

function! TearDown_Test_FormatOnSave_Global()
  call youcompleteme#test#setup#PopGlobal( 'ycm_format_on_save' )
endfunction

function! Test_FormatOnSave_DisabledByDefault()
  let f = s:OpenUnformattedFile()
  silent write
  call assert_equal( s:unformatted, getline( 1, '$' ) )
  call assert_equal( s:unformatted, readfile( f ) )
  call s:TearDownFile( f )
endfunction

function! Test_FormatOnSave_Buffer()
  let f = s:OpenUnformattedFile()
  " As from an ftplugin
  call youcompleteme#EnableFormatOnSaveForThisBuffer()
  silent write
  call assert_equal( s:formatted, readfile( f ) )
  call s:TearDownFile( f )
endfunction

function! SetUp_Test_FormatOnSave_BufferOverridesGlobal()
  call youcompleteme#test#setup#PushGlobal( 'ycm_format_on_save', 1 )
endfunction

function! Test_FormatOnSave_BufferOverridesGlobal()
  let f = s:OpenUnformattedFile()
  let b:ycm_format_on_save = 0
  silent write
  call assert_equal( s:unformatted, readfile( f ) )
  call s:TearDownFile( f )
endfunction

function! TearDown_Test_FormatOnSave_BufferOverridesGlobal()
  call youcompleteme#test#setup#PopGlobal( 'ycm_format_on_save' )
endfunction

function! SetUp_Test_FormatOnSave_NotForPartialWrite()
  call youcompleteme#test#setup#PushGlobal( 'ycm_format_on_save', 1 )
endfunction

function! Test_FormatOnSave_NotForPartialWrite()
  let f = s:OpenUnformattedFile()
  let part = tempname() . '.cc'
  " Writing some of the lines to another file doesn't format the buffer
  silent execute '1write' part
  call assert_equal( s:unformatted, getline( 1, '$' ) )
  call assert_equal( s:unformatted[ : 0 ], readfile( part ) )
  call delete( part )
  call s:TearDownFile( f )
endfunction

function! TearDown_Test_FormatOnSave_NotForPartialWrite()
  call youcompleteme#test#setup#PopGlobal( 'ycm_format_on_save' )
endfunction
