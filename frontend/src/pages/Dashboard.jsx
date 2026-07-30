import React from 'react'

function Dashboard({ user, setUser }) {
    return (
        <div className='text-green-700 text-3xl'>
            Dashbaord - {user.name} ,  {user.email}
        </div>
    )
}

export default Dashboard