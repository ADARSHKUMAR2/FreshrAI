import React from 'react'
import { FiTrash2, FiPlus } from "react-icons/fi"

function Input({ label, value, onChange, placeholder, type = "text" }) {
    return (
        <div className='flex flex-col gap-1'>
            <label className='text-[10px] font-semibold text-black/70 uppercase tracking-wider'>
                {label}
            </label>
            <input
                type={type}
                placeholder={placeholder}
                onChange={(e) => onChange(e.target.value)}
                value={value}
                className='bg-white border-2 border-black/25 text-[#0A0A0A] text-xs rounded-lg px-2.5 py-2 outline-none focus:border-black/60 transition-colors placeholder-black/30 shadow-[0_2px_8px_rgba(0,0,0,0.04)]'
            />
        </div>
    )
}

function TextArea({ label, value, onChange, placeholder, rows = 3 }) {
    return (
        <div className='flex flex-col gap-1'>
            <label className='text-[10px] font-semibold text-black/70 uppercase tracking-wider'>
                {label}
            </label>
            <textarea
                placeholder={placeholder}
                onChange={(e) => onChange(e.target.value)}
                rows={rows}
                value={value}
                className='bg-white border-2 border-black/25 text-[#0A0A0A] text-xs rounded-lg px-2.5 py-2 outline-none focus:border-black/60 transition-colors placeholder-black/30 resize-none shadow-[0_2px_8px_rgba(0,0,0,0.04)]'
            />
        </div>
    )
}

function EntryCard({ children, onRemove }) {
    return (
        <div className='relative overflow-hidden bg-[#F8F9FA] border-2 border-black/15 rounded-xl p-3 shadow-[0_2px_10px_rgba(0,0,0,0.05)]'>
            <button
                onClick={onRemove}
                className='absolute top-2.5 right-2.5 z-10 text-black/35 hover:text-red-500 transition-colors'>
                <FiTrash2 size={13} />
            </button>
            <div className='relative flex flex-col gap-2.5 pr-6'>{children}</div>
        </div>
    )
}

function ResumeForm({ step, data, setData }) {

    if (step === 1) {
        return (
            <div className='flex flex-col gap-3'>

                <Input label="Full Name" value={data.name} onChange={(value) => setData({ ...data, name: value })} placeholder="John Doe" />
                <Input label="Email" value={data.email} onChange={(value) => setData({ ...data, email: value })} placeholder="john.doe@example.com" />
                <Input label="Phone" value={data.phone} onChange={(value) => setData({ ...data, phone: value })} placeholder="123-456-7890" />
                <Input label="Location" value={data.location} onChange={(value) => setData({ ...data, location: value })} placeholder="New York, NY" />
                <Input label="LinkedIn" value={data.linkedin} onChange={(value) => setData({ ...data, linkedin: value })} placeholder="johndoe" />
                <Input label="GitHub" value={data.github} onChange={(value) => setData({ ...data, github: value })} placeholder="johndoe" />
            </div>
        )
    }

    if (step === 2) {
        return (
            <div className='flex flex-col gap-3'>
                <TextArea
                    label="Professional Summary"
                    value={data.summary}
                    rows={5}
                    onChange={(value) => setData({ ...data, summary: value })}
                    placeholder="Experienced software engineer..."
                />

                <p className='text-[10px] text-black/50'>
                    Leavy empty to skip this step
                </p>

            </div>
        )
    }

    if (step === 3) {
        return (
            <div className='flex flex-col gap-3'>
                <TextArea
                    label="Skills (comma separated)"
                    value={data.skills}
                    onChange={(value) => setData({ ...data, skills: value })}
                    placeholder="Python, JavaScript, React, Node.js..."
                    rows={4}
                />

                <p className='text-[10px] text-black/50'>
                    Separate skills with comma
                </p>

            </div>
        )
    }

    if (step === 4) {

        const addExp = () => {
            setData({ ...data, experience: [...data.experience || [], { company: "", role: "", duration: "", description: "" }] })
        }

        const removeExp = (i) => {
            setData({ ...data, experience: data.experience.filter((_, j) => i !== j) })
        }

        const updateExp = (index, field, value) => {

            const updated = data.experience.map((exp, i) =>
                i === index ? { ...exp, [field]: value } : exp
            );
            setData({ ...data, experience: updated })

        }

        return (
            <div className='flex flex-col gap-3'>

                {
                    data?.experience?.length === 0 &&
                    (
                        <p className='text-xs text-black/50 text-center py-3'>
                            No experience added yet. Click the button below to add your first experience.
                        </p>
                    )
                }

                {
                    data?.experience?.map((experience, i) => (
                        <EntryCard
                            key={i}
                            onRemove={() => removeExp(i)}
                        >

                            <Input label="Company Name" value={experience.company} onChange={(value) => updateExp(i, "company", value)} placeholder="Google" />

                            <Input label="Role" value={experience.role} placeholder="Software Engineer" onChange={(value) => updateExp(i, "role", value)} />

                            <Input label="Duration" value={experience.duration} placeholder="3 months" onChange={(value) => updateExp(i, "duration", value)} />

                            <TextArea label="Description" value={experience.description} placeholder="Worked on a variety of projects, including..." onChange={(value) => updateExp(i, "description", value)} />

                        </EntryCard>
                    )
                    )

                }

                <button
                    onClick={addExp}
                    className='flex items-center justify-center gap-1.5 w-full py-2.5 border border-dashed border-black/20 rounded-xl text-xs text-black/45 hover:border-black/40 hover:text-[#0A0A0A] transition-all'>
                    <FiPlus size={13} />Add Experience
                </button>

            </div >
        )
    }

    if (step === 5) {

        const addProj = () => {
            setData({ ...data, projects: [...data.projects || [], { name: "", description: "", techStack: "", github: "" }] })
        }

        const removeProj = (i) => {
            setData({ ...data, projects: data.projects.filter((_, j) => i !== j) })
        }

        const updateProj = (index, field, value) => {

            const updated = data.projects.map((proj, i) =>
                i === index ? { ...proj, [field]: value } : proj
            );
            setData({ ...data, projects: updated })

        }

        return (
            <div className='flex flex-col gap-3'>

                {
                    data?.projects?.length === 0 &&
                    (
                        <p className='text-xs text-black/50 text-center py-3'>
                            No projects added yet. Click the button below to add your first project.
                        </p>
                    )
                }

                {
                    data?.projects?.map((project, i) => (
                        <EntryCard
                            key={i}
                            onRemove={() => removeProj(i)}
                        >

                            <Input label="Project Name" value={project.name} onChange={(value) => updateProj(i, "name", value)} placeholder="FreshrAI" />

                            <Input label="Tech Stack" value={project.techStack} placeholder="React, Node.js, Firebase" onChange={(value) => updateProj(i, "techStack", value)} />

                            <Input label="Github URL" value={project.github} placeholder="https://github.com/adarsh/freshrAI" onChange={(value) => updateProj(i, "github", value)} />

                            <TextArea label="Description" value={project.description} placeholder="A powerful AI-powered resume builder for job seekers." onChange={(value) => updateProj(i, "description", value)} />

                        </EntryCard>
                    )
                    )
                }

                <button
                    onClick={addProj}
                    className='flex items-center justify-center gap-1.5 w-full py-2.5 border border-dashed border-black/20 rounded-xl text-xs text-black/45 hover:border-black/40 hover:text-[#0A0A0A] transition-all'>
                    <FiPlus size={13} />Add Project
                </button>

            </div >
        )
    }

    if (step === 6) {

        const addEdu = () => {
            setData({ ...data, education: [...data.education || [], { school: "", degree: "", field: "", startDate: "", endDate: "", cgpa: "" }] })
        }

        const removeEdu = (i) => {
            setData({ ...data, education: data.education.filter((_, j) => i !== j) })
        }

        const updateEdu = (index, field, value) => {

            const updated = data.education.map((edu, i) =>
                i === index ? { ...edu, [field]: value } : edu
            );
            setData({ ...data, education: updated })

        }

        return (
            <div className='flex flex-col gap-3'>
                {
                    data?.education?.length === 0 &&
                    (
                        <p className='text-xs text-black/50 text-center py-3'>
                            No education added yet. Click the button below to add your first education.
                        </p>
                    )
                }

                {
                    data?.education?.map((education, i) => (
                        <EntryCard
                            key={i}
                            onRemove={() => removeEdu(i)}
                        >

                            <Input label="School" value={education.school} onChange={(value) => updateEdu(i, "school", value)} placeholder="Google" />

                            <Input label="Degree" value={education.degree} placeholder="Bachelor of Science" onChange={(value) => updateEdu(i, "degree", value)} />

                            <Input label="Field of Study" value={education.field} placeholder="Computer Science" onChange={(value) => updateEdu(i, "field", value)} />

                            <Input label="Start Date" value={education.startDate} placeholder="2022" onChange={(value) => updateEdu(i, "startDate", value)} />

                            <Input label="End Date" value={education.endDate} placeholder="2024" onChange={(value) => updateEdu(i, "endDate", value)} />

                            <Input label="CGPA" value={education.cgpa} placeholder="9.8" onChange={(value) => updateEdu(i, "cgpa", value)} />

                        </EntryCard>
                    )
                    )
                }

                <button
                    onClick={addEdu}
                    className='flex items-center justify-center gap-1.5 w-full py-2.5 border border-dashed border-black/20 rounded-xl text-xs text-black/45 hover:border-black/40 hover:text-[#0A0A0A] transition-all'>
                    <FiPlus size={13} />Add Education
                </button>
            </div>

        )
    }
}

export default ResumeForm